#ifndef ROUTING_TYPES_HPP
#define ROUTING_TYPES_HPP

#include <vector>

namespace routing
{

using CostMatrix = std::vector<std::vector<double>>;
using Route = std::vector<std::size_t>;
using Fitness = double;

}

#endif
