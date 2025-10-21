cmake_minimum_required(VERSION 3.21)
project(${SKBUILD_PROJECT_NAME})
# Set Python module name (should match the .pyx filename)
string(REPLACE "-" "_" MODULE_NAME ${SKBUILD_PROJECT_NAME})

# Set C++ standard
set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Optimize for performance
if(CMAKE_BUILD_TYPE STREQUAL "Release")
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -O3 -DNDEBUG")
else()
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -O2")
endif()

# Additional optimization flags for GCC/Clang
# if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
#     set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -march=native -mtune=native -fomit-frame-pointer -fno-stack-protector")
# endif()

# Set build type to Release for better performance
if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()


list(APPEND CMAKE_MODULE_PATH "${CMAKE_SOURCE_DIR}/cmake")

# Find Python and Cython
find_package(Python REQUIRED COMPONENTS Interpreter Development.Module)
find_package(Cython MODULE REQUIRED VERSION 3.0)
include(UseCython)

# Configure Cython module
cython_transpile(src/libcurl/cylibcurl.pyx LANGUAGE CXX OUTPUT_VARIABLE curl_file)

# Create Python module
python_add_library(${MODULE_NAME} MODULE "${curl_file}" WITH_SOABI)

set_target_properties(${MODULE_NAME} PROPERTIES
    INSTALL_RPATH "$ORIGIN/curl/lib"
    BUILD_RPATH "$ORIGIN/curl/lib"
    SKIP_RPATH FALSE
    INSTALL_RPATH_USE_LINK_PATH TRUE
)

# Set curl install and build directories
set(CURL_INSTALL_DIR ${CMAKE_BINARY_DIR}/curl/install)
set(CURL_BUILD_DIR ${CMAKE_BINARY_DIR}/curl/build)

# Build zlib using ExternalProject
include(ExternalProject)
ExternalProject_Add(zlib_external
    SOURCE_DIR ${CMAKE_SOURCE_DIR}/src/third_party/zlib
    BINARY_DIR ${CMAKE_BINARY_DIR}/zlib_build
    INSTALL_DIR ${CURL_INSTALL_DIR}
    CMAKE_ARGS
        -DCMAKE_INSTALL_PREFIX=${CURL_INSTALL_DIR}
        -DCMAKE_BUILD_TYPE=${CMAKE_BUILD_TYPE}
        -DBUILD_SHARED_LIBS=ON
    BUILD_BYPRODUCTS
        ${CURL_INSTALL_DIR}/lib/libz${CMAKE_SHARED_LIBRARY_SUFFIX}
    LOG_DOWNLOAD OFF
    LOG_CONFIGURE ON
    LOG_BUILD ON
    LOG_INSTALL ON
)

# Build curl using ExternalProject with zlib dependency
ExternalProject_Add(curl_external
    DEPENDS zlib_external
    SOURCE_DIR ${CMAKE_SOURCE_DIR}/src/third_party/curl
    BINARY_DIR ${CURL_BUILD_DIR}
    INSTALL_DIR ${CURL_INSTALL_DIR}
    CMAKE_ARGS
        -DCMAKE_INSTALL_PREFIX=${CURL_INSTALL_DIR}
        -DCMAKE_INSTALL_LIBDIR=lib
        -DCMAKE_BUILD_TYPE=${CMAKE_BUILD_TYPE}
        -DBUILD_SHARED_LIBS=ON
        -DBUILD_CURL_EXE=OFF
        -DBUILD_TESTING=OFF
        -DUSE_MANUAL=OFF
        -DUSE_OPENSSL=OFF
        -DENABLE_MANUAL=OFF
        -DCURL_ZLIB=ON
        -DCURL_BROTLI=OFF
        -DCURL_ZSTD=OFF
        -DUSE_NGHTTP2=OFF
        -DCURL_USE_LIBPSL=OFF
        -DCURL_USE_LIBIDN2=OFF
        -DZLIB_FOUND=TRUE
        -DZLIB_INCLUDE_DIR=${CURL_INSTALL_DIR}/include
        -DZLIB_LIBRARY=${CURL_INSTALL_DIR}/lib/libz${CMAKE_SHARED_LIBRARY_SUFFIX}
        -DZLIB_LIBRARIES=${CURL_INSTALL_DIR}/lib/libz${CMAKE_SHARED_LIBRARY_SUFFIX}
        -DZLIB_VERSION_STRING=1.2.13
    BUILD_BYPRODUCTS
        ${CURL_INSTALL_DIR}/lib/libcurl${CMAKE_SHARED_LIBRARY_SUFFIX}
    LOG_DOWNLOAD OFF
    LOG_CONFIGURE ON
    LOG_BUILD ON
    LOG_INSTALL ON
)

# Create a custom target for curl installation
add_custom_target(install_curl
    DEPENDS curl_external
    COMMENT "Installing curl to ${CURL_INSTALL_DIR}"
)

# Add dependency so curl installation happens during build
add_dependencies(${MODULE_NAME} install_curl)

# Create interface library for curl
add_library(curl_interface INTERFACE)

target_include_directories(curl_interface INTERFACE
    ${CURL_INSTALL_DIR}/include
)

target_link_directories(curl_interface INTERFACE
    ${CURL_INSTALL_DIR}/lib
)

target_link_libraries(curl_interface INTERFACE
    curl
)

# Link curl interface to the main module
target_link_libraries(${MODULE_NAME} PRIVATE curl_interface)

# Install the Python module
install(TARGETS ${MODULE_NAME}
    DESTINATION ${SKBUILD_PROJECT_NAME}
)

# Copy curl installation to Python module directory
install(DIRECTORY ${CURL_INSTALL_DIR}/
    DESTINATION ${SKBUILD_PROJECT_NAME}/curl
)
