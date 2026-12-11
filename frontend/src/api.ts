import type { OptimizationDraft } from "./types/drafts";
import type { OptimizationResponse } from "./types/optimization";

export const API_BASE_URL = import.meta.env.VITE_API_URL;

export async function startOptimization(
    request: OptimizationDraft
): Promise<OptimizationResponse> {
    const response = await fetch(`${API_BASE_URL}/api/optimize`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            problem: request
        })
    });

    if (!response.ok) {
        throw new Error("Failed to start optimization")
    }

    return response.json();
}
