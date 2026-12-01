cmake_minimum_required(VERSION 3.28)
project(RoutingBackend LANGUAGES CXX)


# --------------------------------------------------
# Core C++ Target
# --------------------------------------------------

add_library(_ga_core
    OBJECT
        src/routing_optimizer.cpp
        src/config/operator_factory.cpp
        src/config/terminator_factory.cpp
)

target_include_directories(_ga_core
    PUBLIC
        include
    PRIVATE
        external/nlohmann # Used only in .cpp files
)


# --------------------------------------------------
# ga_cpp
# --------------------------------------------------

include(FetchContent)

FetchContent_Declare(
    ga_cpp
    GIT_REPOSITORY https://github.com/onhobson/ga_cpp.git
    GIT_TAG v1.1.0
)

FetchContent_MakeAvailable(ga_cpp)

target_link_libraries(_ga_core 
    PUBLIC 
        ga::ga
)


# --------------------------------------------------
# nanobind
# --------------------------------------------------

find_package(Python 3.10
    REQUIRED COMPONENTS Interpreter Development.Module
)

if (NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Choose the type of build." FORCE)
    set_property(CACHE CMAKE_BUILD_TYPE PROPERTY STRINGS "Debug" "Release" "MinSizeRel" "RelWithDebInfo")
endif()

# Detect the installed nanobind package and import it into CMake
execute_process(
    COMMAND "${Python_EXECUTABLE}" -m nanobind --cmake_dir
    OUTPUT_STRIP_TRAILING_WHITESPACE OUTPUT_VARIABLE nanobind_ROOT)
find_package(nanobind CONFIG REQUIRED)


nanobind_add_module(_ga_bindings
    src/bindings.cpp
)

target_link_libraries(_ga_bindings
    PRIVATE
        _ga_core
)


nanobind_add_stub(
    _ga_bindings_stub
    MODULE _ga_bindings
    OUTPUT ${CMAKE_CURRENT_SOURCE_DIR}/../python/py_ga/_ga_bindings.pyi
    PYTHON_PATH $<TARGET_FILE_DIR:_ga_bindings>
    DEPENDS _ga_bindings
)


install(TARGETS _ga_bindings
    LIBRARY DESTINATION py_ga
    RUNTIME DESTINATION py_ga
)

# install(
#     FILES ${CMAKE_CURRENT_BINARY_DIR}/_ga_bindings.pyi
#     DESTINATION py_ga
# )


# --------------------------------------------------
# GTest
# --------------------------------------------------

option(_GA_CORE_BUILD_TESTS "Build tests" OFF)

if(_GA_CORE_BUILD_TESTS)
    enable_testing()
    
    include(FetchContent)

    FetchContent_Declare(
        googletest
        GIT_REPOSITORY https://github.com/google/googletest.git
        GIT_TAG v1.18.0
    )
    FetchContent_MakeAvailable(googletest)
    
    add_subdirectory(tests)
endif()

