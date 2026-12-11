import type { OptimizationStatus } from "../../types/payloads"

interface StatusInfo {
    status: OptimizationStatus;
    route: number[];
    cost: number | null;
    generation: number;
}

type OptimizationStatusProps = {
    statusInfo: StatusInfo;
    className?: string;
}

/**
 * Displays state information from active OptimizationState.
 * Includes status, csot, and generation.
 */
export default function OptimizationStatus({
    statusInfo,
    className
}: OptimizationStatusProps) {
    const formattedCost = statusInfo.cost !== null
        ? new Intl.NumberFormat('en-US', {
            maximumFractionDigits: 2,
        }).format(statusInfo.cost)
        : "—";

    return (
        <div className={className}>
            <dl className="grid grid-cols-2 gap-2 sm:grid-cols-3">
                <div className="min-w-0 rounded-lg bg-gray-50 p-3">
                    <dt className="text-xs font-medium text-gray-500">
                        Status
                    </dt>
                    <dd className="mt-1 text-sm font-semibold capitalize text-gray-900">
                        {statusInfo.status}
                    </dd>
                </div>
                <div className="min-w-0 rounded-lg bg-gray-50 p-3">
                    <dt className="text-xs font-medium text-gray-500">
                        Cost
                    </dt>
                    <dd className="mt-1 text-sm font-semibold text-gray-900">
                        {formattedCost}
                    </dd>
                </div>
                <div className="min-w-0 rounded-lg bg-gray-50 p-3">
                    <dt className="text-xs font-medium text-gray-500">
                        Generation
                    </dt>
                    <dd className="mt-1 text-sm font-semibold text-gray-900">
                        {statusInfo.generation}
                    </dd>
                </div>
            </dl>

            <section className="min-w-0 rounded-lg bg-gray-50 px-3 pt-3">
                <h3 className="text-xs font-medium text-gray-500" id="current-route-heading">
                    Current route (location IDs)
                </h3>
                <div
                    className="mt-1 pb-3 overflow-x-auto"
                    tabIndex={0}
                >
                    {statusInfo.route.length === 0 ? (
                        <span className="text-sm text-gray-500">
                            No route
                        </span>
                    ) : (
                        <ol className="flex w-max items-center gap-2 whitespace-nowrap text-sm font-medium text-gray-900">
                            {statusInfo.route.map((locationId, index) => (
                                <li className="flex items-center gap-2" key={`${locationId}-${index}`}>
                                    {index > 0 && <span>→</span>}
                                    <span>{locationId}</span>
                                </li>
                            ))}
                        </ol>
                    )}
                </div>
            </section>
        </div>
    )
}
