# The pinned CGAL header uses boost::prior without including its declaration.
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_SOURCE_DIR)
    function(sorca_mac_cgal_headers)
        set_source_files_properties("${CMAKE_SOURCE_DIR}/src/libslic3r/ChromaMatterLooseFacePartition.cpp"
            DIRECTORY "${CMAKE_SOURCE_DIR}/src/libslic3r"
            PROPERTIES COMPILE_OPTIONS "-include;boost/next_prior.hpp")
        # Darwin's <sys/sysctl.h> refers to ::session. Read it before GUI
        # headers make Slic3r::GUI::session visible to Boost.Interprocess.
        # Preserve the usual GUI prefix, but do not use a compiled prefix
        # for this one translation unit. The common source stays unchanged.
        if(APPLE)
            set(early "${CMAKE_BINARY_DIR}/snorca-viewer-prefix.hpp")
            file(WRITE "${early}" "#include <sys/types.h>\n#include <sys/sysctl.h>\n#include \"${CMAKE_SOURCE_DIR}/src/slic3r/pchheader.hpp\"\n")
            set_source_files_properties("${CMAKE_SOURCE_DIR}/src/slic3r/GUI/GCodeViewer.cpp"
                DIRECTORY "${CMAKE_SOURCE_DIR}/src/slic3r"
                PROPERTIES SKIP_PRECOMPILE_HEADERS ON COMPILE_OPTIONS "-include;${early}")
        endif()
    endfunction()
    cmake_language(DEFER CALL sorca_mac_cgal_headers)
endif()
