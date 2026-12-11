import { useRef } from "react"

type LocationDraft = {
  id: number;
  name: string;
  address: string;
};

interface LocationInputProps {
    locationsDraft: LocationDraft[],
    setLocations: (changed: LocationDraft[]) => void,
    setSampleLocations: (lastId: number) => void,
}

/**
 * Handles location information user input.
 * 
 * Provides functionality for modifying, adding, and removing locations from draft problem.
 */
export function LocationInput({
    locationsDraft, 
    setLocations,
    setSampleLocations
}: LocationInputProps) {
    // ID used internally for React keys
    const nextLocationId = useRef(locationsDraft.length);

    const inputClass =
        "w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm shadow-sm transition focus:border-blue-500";


    return (
        <fieldset className="flex min-h-0 flex-1 flex-col space-y-3 rounded-md border border-gray-200 p-3">
            <legend>Locations</legend>
            <div className="min-h-0 flex-1 space-y-3 overflow-y-auto">
                {locationsDraft.map((location, index) => (
                    <fieldset 
                        key={location.id}
                        className="grid grid-cols-1 gap-3 rounded-md border border-gray-200 p-3 md:grid-cols-6"
                    >
                        <legend className="px-1">Location {index + 1}</legend>

                        <label className="flex flex-col gap-1 md:col-span-2">
                            Name: 
                            <input
                                type="text"
                                name="name"
                                value={location.name}
                                onChange={(e) => {
                                    const { value } = e.target;
                                    
                                    setLocations(locationsDraft.map((loc, i) => { 
                                        return i === index
                                            ? { ...loc, name: value }
                                            : loc
                                    }));
                                }}
                                required
                                className={inputClass}
                            />
                        </label>

                        <label className="flex flex-col gap-1 md:col-span-3">
                            Address: 
                            <input
                                type="text"
                                name="address"
                                value={location.address}
                                onChange={(e) => {
                                    const { value } = e.target;
                                    
                                    setLocations(locationsDraft.map((loc, i) => { 
                                        return i === index
                                            ? { ...loc, address: value }
                                            : loc
                                    }));
                                }}
                                required
                                className={inputClass}
                            />
                        </label>

{/*                         
                        <div className="flex flex-col gap-1 md:col-span-1">
                            <div className="block"></div> */}
                            <button
                                type="button"
                                onClick={() => setLocations(
                                    locationsDraft.filter((loc) => loc.id !== location.id)
                                )}
                                className="mt-7 rounded-md bg-red-500 p-2 text-sm font-medium text-white transition hover:bg-red-700"
                            >
                                Remove location
                            </button>
                        {/* </div> */}
                    </fieldset>
                ))}
            </div>

            <div className="flex shrink-0">
                <button
                        type="button"
                        onClick={() => {
                            setLocations(
                                [...locationsDraft, { id: nextLocationId.current, name: "", address: "" }]
                            );
                            nextLocationId.current++;
                        }}
                        className="rounded-md bg-sky-400 p-2 text-sm font-medium text-gray-900 transition hover:bg-sky-600"
                    >
                        Add location
                </button>
                        
                <button 
                        type="button"
                        onClick={() => setSampleLocations(nextLocationId.current)}
                        className="w-fit ml-4 rounded-md bg-emerald-500 p-2 text-sm font-medium text-gray-900 transition hover:bg-emerald-600"
                >
                        Sample Locations
                </button>
                    
                <button
                        type="button"
                        onClick={() => setLocations([])}
                        className="rounded-md ml-auto bg-red-500 p-2 text-sm font-medium text-white transition hover:bg-red-700"
                >
                        Remove All
                </button>
            </div>

        </fieldset>
    )
}
