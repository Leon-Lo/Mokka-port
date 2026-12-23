# macOS port: Qt 6 (Phonon is replaced by Qt Multimedia).
FIND_PACKAGE(Qt6 REQUIRED COMPONENTS Core Gui Widgets Network Multimedia MultimediaWidgets OpenGLWidgets Core5Compat)
SET(CMAKE_AUTOMOC ON)
SET(CMAKE_AUTOUIC ON)
SET(CMAKE_AUTORCC ON)

SET(MOKKA_VERSION_MAJOR 0)
SET(MOKKA_VERSION_MINOR 6)
SET(MOKKA_VERSION_PATCH 0)
IF (MOKKA_VERSION_PATCH EQUAL 0)
  SET(MOKKA_VERSION_STRING "${MOKKA_VERSION_MAJOR}.${MOKKA_VERSION_MINOR}")
ELSE (MOKKA_VERSION_PATCH EQUAL 0)
  SET(MOKKA_VERSION_STRING "${MOKKA_VERSION_MAJOR}.${MOKKA_VERSION_MINOR}.${MOKKA_VERSION_PATCH}")
ENDIF (MOKKA_VERSION_PATCH EQUAL 0)

INCLUDE(${BTK_CMAKE_MODULE_PATH}/btkMinizipSources.cmake)

CONFIGURE_FILE(${CMAKE_CURRENT_SOURCE_DIR}/mokkaConfigure.h.in
               ${CMAKE_CURRENT_BINARY_DIR}/mokkaConfigure.h @ONLY IMMEDIATE)

SET(Mokka_CPP
  Acquisition.cpp
  About.cpp
  AbstractMultiView.cpp
  AbstractView.cpp
  ChartCycleSettingDialog.cpp
  ChartCycleSettingsManager.cpp
  ChartDialog.cpp
  ChartOptionsWidget.cpp
  ChartWidget.cpp
  CompositeView.cpp
  ExportASCIIDialog.cpp
  ExportSTLDialog.cpp
	ExportImageSeriesDialog.cpp
  FileInfoDockWidget.cpp
  ImportAssistantDialog.cpp
  LoggerWidget.cpp
  LoggerVTKOutput.cpp
  MainWindow.cpp
  Metadata.cpp
  MetadataView.cpp
  Model.cpp
  ModelDockWidget.cpp
  ModelTreeWidget.cpp
  MultiViewWidget.cpp
  NewEventDialog.cpp
  NewItemDialog.cpp
  NewLayoutDialog.cpp
  NewModelDialog.cpp
  NewSegmentDialog.cpp
  Preferences_Layouts.cpp
  ProgressWidget.cpp
  TimeEventBarWidget.cpp
  TimeEventControlerWidget.cpp
  TimeEventFunctors.cpp
  ToolsData.cpp
  ToolsManager.cpp
  Tools/AnalogToolOptionDialog.cpp
  Tools/FilterAnalog.cpp
  Tools/GaitEventDetection.cpp
  Tools/RectifyAnalog.cpp
  Tools/RemoveAnalogOffset.cpp
  Tools/ScaleAnalog.cpp
  Tools/SmoothAnalog.cpp
  UndoCommands.cpp
  UpdateManager.cpp
  UpdateManager_controller.cpp
  UpdateManager_installer.cpp
  UpdateManager_version.cpp
  Viz3DWidget.cpp
  VideoWidget.cpp
  VizRendererWidget.cpp
  main.cpp
  ${BTK_MINIZIP_SRCS}
  )

SET(Mokka_H
  Acquisition.h
  AbstractMultiView.h
  AbstractView.h
  ChartCycleSettingDialog.h
  ChartCycleSettingsManager.h
  ChartDialog.h
  ChartOptionsWidget.h
  ChartWidget.h
  CompositeView.h
  ExportASCIIDialog.h
  ExportSTLDialog.h
	ExportImageSeriesDialog.h
  FileInfoDockWidget.h
  ImportAssistantDialog.h
  LoggerWidget.h
  MainWindow.h
  MetadataView.h
  Metadata.h
  Model.h
  ModelDockWidget.h
  ModelTreeWidget.h
  MultiViewWidget.h
  NewEventDialog.h
  NewItemDialog.h
  NewSegmentDialog.h
  Preferences_Layouts.h
  ProgressWidget.h
  TimeEventBarWidget.h
  TimeEventControlerWidget.h
  ToolsManager.h
  Tools/AnalogToolOptionDialog.h
  Tools/FilterAnalogDialog.h
  Tools/GaitEventDetectionDialog.h
  Tools/RemoveAnalogOffsetDialog.h
  Tools/ScaleAnalogDialog.h
  Tools/SmoothAnalogDialog.h
  UpdateManager.h
  UpdateManager_p.h
  Viz3DWidget.h
  VideoWidget.h
  )

SET(Mokka_UI
  About.ui
  AbstractView.ui
  ChartCycleSettingDialog.ui
  ChartOptionsWidget.ui
  ExportASCIIDialog.ui
  ExportSTLDialog.ui
	ExportImageSeriesDialog.ui
  FileInfoDockWidget.ui
  ImportAssistantDialog.ui
  MainWindow.ui
  Metadata.ui
  ModelDockWidget.ui
  NewEventDialog.ui
  NewItemDialog.ui
  NewSegmentDialog.ui
  ProgressWidget.ui
  TimeEventControlerWidget.ui
  Tools/AnalogToolOptionDialog.ui
  Tools/GaitEventDetectionDialog.ui
  UpdateManagerNewVersionDialog.ui
  UpdateManagerInstallerDialog.ui
  )

SET(Mokka_QRC
  images.qrc)

IF(APPLE)
  SET(Mokka_UI ${Mokka_UI} Preferences_mac.ui)
  SET(Mokka_H ${Mokka_H} Preferences_mac.h)
  SET(Mokka_CPP ${Mokka_CPP} Preferences_mac.mm)
ELSE(APPLE)
  SET(Mokka_UI ${Mokka_UI} Preferences.ui)
  SET(Mokka_H ${Mokka_H} Preferences.h)
  SET(Mokka_CPP ${Mokka_CPP} Preferences.cpp)
ENDIF(APPLE)

INCLUDE_DIRECTORIES(${CMAKE_CURRENT_BINARY_DIR}
                    ${CMAKE_CURRENT_SOURCE_DIR}
                    ${BTK_SOURCE_DIR}/Utilities/ParserCmdLine
                    ${BTK_MINIZIP_INCLUDE_DIR})

# AUTOUIC looks for the .ui files next to the sources (and in Tools/).
SET(CMAKE_AUTOUIC_SEARCH_PATHS ${CMAKE_CURRENT_SOURCE_DIR} ${CMAKE_CURRENT_SOURCE_DIR}/Tools)

IF(WIN32)
  FILE(WRITE "${CMAKE_CURRENT_BINARY_DIR}/Icon.rc" "IDI_ICON1 ICON DISCARDABLE \"Resources\\Mokka.ico\"")
  CONFIGURE_FILE(${CMAKE_CURRENT_SOURCE_DIR}/Resources/Mokka.rc.in
                 ${CMAKE_CURRENT_BINARY_DIR}/InfoVersion.rc @ONLY IMMEDIATE)
  SET(Mokka_CPP ${Mokka_CPP} InfoVersion.rc)
  SET(GUI WIN32)
  SET(MOKKA_ICON "${CMAKE_CURRENT_BINARY_DIR}/Icon.rc")
  SET(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} /SUBSYSTEM:WINDOWS")
ELSEIF(APPLE)
  SET(GUI MACOSX_BUNDLE)
  SET(MACOSX_BUNDLE_ICON_FILE "Mokka.icns")
  SET(MACOSX_BUNDLE_INFO_STRING "${MOKKA_VERSION_STRING}, Copyright 2009-2013 Arnaud Barré; macOS port 2026.")
  SET(MACOSX_BUNDLE_GUI_IDENTIFIER "org.btk.Mokka")
  SET(MACOSX_BUNDLE_BUNDLE_NAME "Mokka")
  SET(MACOSX_BUNDLE_EXECUTABLE_NAME "Mokka")
  SET(MACOSX_BUNDLE_SHORT_VERSION_STRING "${MOKKA_VERSION_STRING}")
  SET(MACOSX_BUNDLE_LONG_VERSION_STRING "Version ${MOKKA_VERSION_STRING}")
  SET(MACOSX_BUNDLE_BUNDLE_VERSION "1")
  SET(MACOSX_BUNDLE_COPYRIGHT "© 2009-2013 Arnaud Barré; macOS port 2026")
  SET(MOKKA_ICON "${CMAKE_CURRENT_SOURCE_DIR}/Resources/${MACOSX_BUNDLE_ICON_FILE}")
  SET_SOURCE_FILES_PROPERTIES("${MOKKA_ICON}" PROPERTIES MACOSX_PACKAGE_LOCATION Resources)
  
  # -------- Function to build OS X Stand Alone Bundles -----------------
  FUNCTION(MakeOSXBundleApp target binary_dir install_dir)
    SET (OSX_MAKE_STANDALONE_BUNDLE_BASH_SCRIPT "${CMAKE_CURRENT_BINARY_DIR}/OSXBundle.sh")
    SET (OSX_MAKE_STANDALONE_BUNDLE_CMAKE_SCRIPT "${CMAKE_CURRENT_BINARY_DIR}/OSXBundle.cmake")
    CONFIGURE_FILE("${BTK_CMAKE_MODULE_PATH}/OSXBundle/CompleteBundle.cmake.in" "${OSX_MAKE_STANDALONE_BUNDLE_CMAKE_SCRIPT}" @ONLY IMMEDIATE)
    CONFIGURE_FILE("${BTK_CMAKE_MODULE_PATH}/OSXBundle/CreateBundle.sh.in" "${OSX_MAKE_STANDALONE_BUNDLE_BASH_SCRIPT}" @ONLY IMMEDIATE)
    INSTALL(SCRIPT "${OSX_MAKE_STANDALONE_BUNDLE_CMAKE_SCRIPT}")
  ENDFUNCTION(MakeOSXBundleApp)
ENDIF(WIN32)

ADD_EXECUTABLE(Mokka ${GUI} ${MOKKA_ICON} ${Mokka_UI} ${Mokka_H} ${Mokka_QRC} ${Mokka_CPP})
TARGET_LINK_LIBRARIES(Mokka BTKCommon BTKIO BTKBasicFilters BTKVTK ${VTK_LIBRARIES}
                      Qt6::Widgets Qt6::Network Qt6::Multimedia Qt6::MultimediaWidgets Qt6::OpenGLWidgets Qt6::Core5Compat)
# VTK 9: register the object factories (OpenGL2 rendering, FreeType, ...).
VTK_MODULE_AUTOINIT(TARGETS Mokka MODULES ${VTK_LIBRARIES})
IF(APPLE)
  TARGET_LINK_LIBRARIES(Mokka "-framework Cocoa")
ENDIF()

SET(MOKKA_HELP_DIR "${BTK_EXECUTABLE_PATH}/MokkaHelp")
IF(WIN32)
  TARGET_LINK_LIBRARIES(Mokka ${QT_QTMAIN_LIBRARY})
ELSEIF(APPLE)
  CONFIGURE_FILE("${BTK_CMAKE_MODULE_PATH}/OSXBundle/ApplicationInfo.plist.in" "${CMAKE_CURRENT_BINARY_DIR}/MokkaInfo.plist")
  SET_TARGET_PROPERTIES(Mokka PROPERTIES MACOSX_BUNDLE_INFO_PLIST "${CMAKE_CURRENT_BINARY_DIR}/MokkaInfo.plist")
  SET(MOKKA_HELP_DIR "${BTK_EXECUTABLE_PATH}/Mokka.app/Contents/Resources/MokkaHelp")
ENDIF(WIN32)

IF(EXISTS "${BTK_BINARY_DIR}/Documentation/MokkaHelp")
  ADD_CUSTOM_COMMAND(TARGET Mokka PRE_LINK
                     COMMAND ${CMAKE_COMMAND} -E copy_directory "${BTK_BINARY_DIR}/Documentation/MokkaHelp" "${MOKKA_HELP_DIR}")
ENDIF()

# Installation
IF(NOT BTK_INSTALL_NO_RUNTIME)
  IF(APPLE) # MacOS: the bundle is made self-contained with macdeployqt (see Packaging/macOS).
    INSTALL(TARGETS Mokka BUNDLE DESTINATION . COMPONENT RuntimeLibraries)
  ELSE(APPLE)
    INSTALL(TARGETS Mokka RUNTIME DESTINATION ${BTK_INSTALL_BIN_DIR_CM24} COMPONENT RuntimeLibraries)
    IF(WIN32) # Windows
      IF(EXISTS "${BTK_BINARY_DIR}/Documentation/MokkaHelp")
        INSTALL(DIRECTORY "${BTK_BINARY_DIR}/Documentation/MokkaHelp" DESTINATION "${BTK_INSTALL_BIN_DIR_CM24}")
      ENDIF(EXISTS "${BTK_BINARY_DIR}/Documentation/MokkaHelp")
    ELSE(WIN32) # Linux
      IF(EXISTS "${BTK_BINARY_DIR}/Documentation/MokkaHelp")
        INSTALL(DIRECTORY "${BTK_BINARY_DIR}/Documentation/MokkaHelp" DESTINATION "${CMAKE_INSTALL_PREFIX}/share/doc/btk/mokka")
      ENDIF(EXISTS "${BTK_BINARY_DIR}/Documentation/MokkaHelp")
      # Desktop integration: launcher, icons, file types and AppStream metadata (see Packaging/Linux).
      SET(MOKKA_APP_ID "io.github.Leon_Lo.Mokka")
      SET(MOKKA_LINUX_DIR "${BTK_SOURCE_DIR}/Packaging/Linux")
      INSTALL(FILES "${MOKKA_LINUX_DIR}/${MOKKA_APP_ID}.desktop" DESTINATION share/applications)
      INSTALL(FILES "${MOKKA_LINUX_DIR}/${MOKKA_APP_ID}.metainfo.xml" DESTINATION share/metainfo)
      INSTALL(FILES "${MOKKA_LINUX_DIR}/${MOKKA_APP_ID}.mime.xml" DESTINATION share/mime/packages RENAME "${MOKKA_APP_ID}.xml")
      INSTALL(FILES "${CMAKE_CURRENT_SOURCE_DIR}/Resources/Images/Mokka_128.png" DESTINATION share/icons/hicolor/128x128/apps RENAME "${MOKKA_APP_ID}.png")
      FOREACH(_size 256 512)
        INSTALL(FILES "${MOKKA_LINUX_DIR}/icons/${_size}.png" DESTINATION share/icons/hicolor/${_size}x${_size}/apps RENAME "${MOKKA_APP_ID}.png")
      ENDFOREACH()
      # Licenses of Mokka and the libraries built into it.
      SET(_lic "share/licenses/${MOKKA_APP_ID}")
      INSTALL(FILES "${MOKKA_LINUX_DIR}/THIRD_PARTY_NOTICES.txt" DESTINATION ${_lic})
      INSTALL(FILES "${BTK_SOURCE_DIR}/Copyright.txt" DESTINATION ${_lic} RENAME Mokka-BTK-Copyright.txt)
      INSTALL(FILES "${BTK_SOURCE_DIR}/Utilities/Open3DMotion/LICENSE.txt" DESTINATION ${_lic} RENAME Open3DMotion-LICENSE.txt)
      INSTALL(FILES "${BTK_SOURCE_DIR}/Utilities/ParserCmdLine/COPYING" DESTINATION ${_lic} RENAME ParserCmdLine-COPYING.txt)
      INSTALL(FILES "${BTK_SOURCE_DIR}/Utilities/pugixml/readme.txt" DESTINATION ${_lic} RENAME pugixml-readme.txt)
      INSTALL(FILES "${BTK_SOURCE_DIR}/Utilities/zlib/README" DESTINATION ${_lic} RENAME zlib-README.txt)
      INSTALL(FILES "${BTK_SOURCE_DIR}/Utilities/eigen3/COPYING.MPL2" DESTINATION ${_lic} RENAME Eigen-COPYING.MPL2.txt)
      INSTALL(FILES "${BTK_SOURCE_DIR}/Utilities/libb64/LICENSE.txt" DESTINATION ${_lic} RENAME libb64-LICENSE.txt)
    ENDIF(WIN32)
  ENDIF(APPLE)
ENDIF(NOT BTK_INSTALL_NO_RUNTIME)

# -----------------------------------------------------------------------------

# Mokka Updater (for Windows Vista/7 only)
IF(WIN32)
  SET(MokkaUpdater_SRC
      Updater/main.cpp
      Updater/InfoVersion.rc
      Updater/Icon.rc)
  
  ADD_EXECUTABLE(MokkaUpdater WIN32 ${MokkaUpdater_SRC})
  TARGET_LINK_LIBRARIES(MokkaUpdater ${QT_LIBRARIES} ${QT_QTMAIN_LIBRARY})
ENDIF(WIN32)
