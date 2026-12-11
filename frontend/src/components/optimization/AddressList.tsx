import type { OptimizationLocation } from "../../types/optimization"

type AddressListProps = {
    locations: OptimizationLocation[];
    className?: string;
}

/**
 *  Displays all locations in given location list as a data list showing: ID, Name, Address
 */ 
export default function AddressList({
    locations,
    className
}: AddressListProps) {
    return (
        <section className={className + " min-w-0 rounded-lg bg-gray-50"}>
            {locations.length === 0 ? (
                <div className="rounded-lg bg-gray-50 p-3 text-sm text-gray-500">
                    No locations
                </div>
            ) : (
                <ul className="space-y-1">
                    {locations.map((loc) => (
                        <li className="rounded-lg bg-gray-100 p-3" key={loc.id}>
                            <dl className="grid grid-cols-6 gap-2 sm:grid-cols-12">
                                <div>
                                    <dt className="text-xs font-medium text-gray-500">ID</dt>
                                    <dd className="mt-1 wrap-break-word text-sm font-semibold text-gray-900">
                                        {loc.id}
                                    </dd>
                                </div>
                                <div className="col-span-4">
                                    <dt className="text-xs font-medium text-gray-500">Name</dt>
                                    <dd className="mt-1 wrap-break-word text-sm font-semibold text-gray-900">
                                        {loc.name}
                                    </dd>
                                </div>
                                <div className="col-span-7">
                                    <dt className="text-xs font-medium text-gray-500">Address</dt>
                                    <dd className="mt-1 wrap-break-word text-sm font-semibold text-gray-900">
                                        {loc.address}
                                    </dd>
                                </div>
                            </dl>
                        </li>
                    ))}
                </ul>
            )}
        </section>
    )
}
