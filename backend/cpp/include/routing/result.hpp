#ifndef ROUTING_RESULT_HPP
#define ROUTING_RESULT_HPP

#include "routing/utils/types.hpp"

namespace routing
{

struct RoutingResult
{
    routing::Route bestRoute;
    routing::Fitness bestCost;
    std::size_t numGenerations;
};

}

#endif
