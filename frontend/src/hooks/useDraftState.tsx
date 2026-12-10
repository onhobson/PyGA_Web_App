import { useState } from "react";
import type { OptimizationDraft, LocationDraft } from "../types/drafts";


const defaultState: OptimizationDraft = {
    locations: [],
    config: {
        population_size: 10,
        elite_count: 1,
        tournament_size: 2,
        callback_interval: 100,
        crossover_rate: 0.8
    },
    operators: {
        crossover: [
            { type: "alternating_edge", weight: 1.0 },
            { type: "order", weight: 1.0 },
            { type: "edge_recombination", weight: 1.0 }
        ],
        mutate: [
            { type: "insert", weight: 1.0 },
            { type: "inversion", weight: 1.0 },
            { type: "scramble", weight: 1.0 },
            { type: "swap", weight: 1.0 }
        ]
    },
    termination_policy: {
        max_generation: 1000,
        condition: { type: "none" }
    },
    cost_metric: "distance"
};

const sampleLocations: Array<[string, string]> = [
    [ "Detroit Institute of Arts", "5200 Woodward Ave, Detroit, MI 48202" ],
    [ "Historic Fort Wayne", "6325 W Jefferson Ave, Detroit, MI 48209" ],
    [ "Motown Museum", "2648 W Grand Blvd, Detroit, MI 48208" ],
    [ "Charles H. Wright Museum of African American History", "315 E Warren Ave, Detroit, MI 48201" ],
    [ "Detroit Historical Museum", "5401 Woodward Ave, Detroit, MI 48202" ],
    [ "Ford Piquette Avenue Plant", "461 Piquette Ave, Detroit, MI 48202" ],
    [ "Belle Isle Park", "99 Pleasure Dr, Detroit, MI 48207" ],
    [ "Dossin Great Lakes Museum", "100 Strand Dr, Detroit, MI 48207" ],
    [ "Eastern Market", "2934 Russell St, Detroit, MI 48207" ],
    [ "Detroit Riverwalk", "1340 Atwater St, Detroit, MI 48207" ],
    [ "Fox Theatre", "2211 Woodward Ave, Detroit, MI 48201" ],
    [ "Guardian Building", "500 Griswold St, Detroit, MI 48226" ],
    [ "Fisher Building", "3011 W Grand Blvd, Detroit, MI 48202" ],
    [ "Campus Martius Park", "800 Woodward Ave, Detroit, MI 48226" ],
    [ "The Heidelberg Project", "3600 Heidelberg St, Detroit, MI 48207" ],
    [ "The Henry Ford Museum of American Innovation", "20900 Oakwood Blvd, Dearborn, MI 48124" ],
    [ "Greenfield Village", "20900 Oakwood Blvd, Dearborn, MI 48124" ],
    [ "Detroit Zoo", "8450 W 10 Mile Rd, Royal Oak, MI 48067" ],
    [ "Edsel & Eleanor Ford House", "1100 Lake Shore Rd, Grosse Pointe Shores, MI 48236" ],
    [ "Cranbrook Art Museum", "39221 Woodward Ave, Bloomfield Hills, MI 48304" ],
    [ "Marvin's Marvelous Mechanical Museum", "31005 Orchard Lake Rd, Farmington Hills, MI 48334" ],
    [ "Meadow Brook Hall", "350 Estate Dr, Rochester, MI 48309" ],
    [ "SEA LIFE Michigan Aquarium", "4316 Baldwin Rd, Auburn Hills, MI 48326" ],
    [ "Kensington Metropark", "4570 Huron River Pkwy, Milford, MI 48380" ],
    [ "Maybury State Park", "20145 Beck Rd, Northville, MI 48167" ],
    [ "Plymouth Historical Museum", "155 S Main St, Plymouth, MI 48170" ],
    [ "Yankee Air Museum", "47884 D St, Belleville, MI 48111" ],
    [ "Lake St. Clair Metropark", "31300 Metro Pkwy, Harrison Township, MI 48045" ],
    [ "River Raisin National Battlefield Park", "333 N Dixie Hwy, Monroe, MI 48162" ],
    [ "Ann Arbor Hands-On Museum", "220 E Ann St, Ann Arbor, MI 48104" ]
];

/**
 * Handles user input data for an optimization request.   
 * Stores input data within a `draft: OptimizationDraft`.   
 */
export default function useDraftState() {
    const [draft, setDraft] = useState<OptimizationDraft>(defaultState);

    // Replaces locations in draft with pre-defined sample locations
    const setSampleLocations = (nextId: number) => {
        setDraft((current) => ({
            ...current,
            locations: sampleLocations.map((sampleLoc) => {
                const loc: LocationDraft = { 
                    id: nextId, 
                    name: sampleLoc[0], 
                    address: sampleLoc[1] 
                };
                nextId++;
                return loc;
            })
        }))
    }

    return { draft, setDraft, setSampleLocations };
}
