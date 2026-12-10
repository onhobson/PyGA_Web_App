import { useCallback, useEffect, useRef } from "react";


/** 
 * Slows down incoming events using a delayed queue mechanism.   
 * Meant to allow changing state of a fast algorithm to be perceived.
 */
export default function useEventDripFeed(delayTime = 100) {
    const queue = useRef<Array<() => void>>([]);
    const timer = useRef<ReturnType<typeof setTimeout> | null>(null);

    /** Iterative calls every stored event in queue at `delayTime` intervals */
    const scheduleNext = useCallback(() => {
        timer.current = setTimeout(() => {
            timer.current = null;
            const deliver = queue.current.shift();

            try {
                deliver?.();
            }
            finally {
                if (queue.current.length > 0) {
                    scheduleNext();
                }
            }
        }, delayTime);
    }, [delayTime]);

    /** Adds event to queue. Schedules queue consumption. */
    const addEvent = useCallback((deliver: () => void) => {
        queue.current.push(deliver);
        if (timer.current === null) {
            scheduleNext();
        }
    }, [scheduleNext]);

    const clearEvents = useCallback(() => {
        queue.current = [];
        if (timer.current !== null) {
            clearTimeout(timer.current);
            timer.current = null;
        }
    }, []);

    // Runs cleanup function on unmount; Ensure no lingering events in queue
    useEffect(() => clearEvents, [clearEvents]);

    return { addEvent, clearEvents };
}
