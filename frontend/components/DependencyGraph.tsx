"use client";

import React, { useEffect, useRef, useMemo } from "react";
import cytoscape from "cytoscape";
import dagre from "cytoscape-dagre";
import CytoscapeComponent from "react-cytoscapejs";

// Register dagre layout
if (typeof window !== "undefined" && !cytoscape.prototype.dagre) {
    cytoscape.use(dagre);
}

interface Node {
    id: string;
    name: string;
}

interface Link {
    source: string;
    target: string;
    weight: number;
}

interface GraphData {
    nodes: Node[];
    links: Link[];
}

interface Props {
    data: GraphData;
    onNodeClick: (nodeId: string) => void;
}

const DependencyGraph: React.FC<Props> = ({ data, onNodeClick }) => {
    const cyRef = useRef<cytoscape.Core | null>(null);

    const elements = useMemo(() => {
        const nodes = data.nodes.map((node) => ({
            data: { id: node.id, label: node.id },
        }));

        const edges = data.links.map((link) => ({
            data: {
                source: link.source,
                target: link.target,
                label: Math.round(link.weight).toString(),
            },
        }));

        return [...nodes, ...edges];
    }, [data]);

    const style: cytoscape.Stylesheet[] = [
        {
            selector: "node",
            style: {
                "background-color": (ele: any) =>
                    ele.data("id") === "edge-service" ? "#3b82f6" : "#10b981",
                label: "data(label)",
                "text-valign": "center",
                "text-halign": "right",
                "text-margin-x": 10,
                color: "#ffffff",
                "font-size": "12px",
                width: 25,
                height: 25,
            },
        },
        {
            selector: "edge",
            style: {
                width: 2,
                "line-color": "#4b5563",
                "target-arrow-color": "#4b5563",
                "target-arrow-shape": "triangle",
                "curve-style": "bezier",
                label: "data(label)",
                "font-size": "10px",
                color: "#fbbf24", // Yellow for weight
                "text-background-opacity": 1,
                "text-background-color": "#1f2937", // Dark background for readability
                "text-background-padding": "2px",
                "text-background-shape": "roundrectangle",
                "edge-text-rotation": "autorotate",
            },
        },
    ];

    const layout = {
        name: "dagre",
        rankDir: "TB", // Top to Bottom
        spacingFactor: 1.2,
        animate: true,
    };

    useEffect(() => {
        if (cyRef.current) {
            cyRef.current.layout(layout).run();
            cyRef.current.on('tap', 'node', (evt) => {
                const node = evt.target;
                onNodeClick({ id: node.id() } as any);
            });
        }
    }, [elements]);

    return (
        <div className="w-full h-full bg-slate-900 overflow-hidden relative">
            <CytoscapeComponent
                elements={elements}
                style={{ width: "100%", height: "100%" }}
                stylesheet={style}
                layout={layout}
                cy={(cy) => {
                    cyRef.current = cy;
                }}
                userZoomingEnabled={true}
                userPanningEnabled={true}
            />
            <div className="absolute top-4 left-4 text-xs text-slate-400 pointer-events-none">
                Cytoscape.js Visualization • Click nodes to analyze
            </div>
        </div>
    );
};

export default DependencyGraph;
