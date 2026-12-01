/**
 * Accepts JSON string
 * 
 * Parses JSON string
 *  Constructs ga::TerminationPolicy object from JSON string
 * 
 * Return ga::TerminationPolicy
 */
#ifndef ROUTING_TERMINATOR_FACTORY_HPP
#define ROUTING_TERMINATOR_FACTORY_HPP

#include "routing/utils/types.hpp"

#include <ga/ga.hpp>

#include <functional>
#include <string>

namespace routing
{

using RuntimeCondition = 
    std::function<bool(
        const ga::context::TerminationContext<Fitness>&
    )>;

ga::terminate::TerminationPolicy<RuntimeCondition> makeTerminationPolicy(const std::string& jsonString);

}

#endif
