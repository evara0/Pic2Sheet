!macro NSIS_HOOK_POSTINSTALL
  WriteRegStr HKCU "Software\${PRODUCTNAME}" "InstallDir" "$INSTDIR"
!macroend

!macro NSIS_HOOK_PREUNINSTALL
  ReadRegStr $0 HKCU "Software\${PRODUCTNAME}" "InstallDir"
  ${If} $UpdateMode <> 1
  ${AndIf} $0 != ""
  ${AndIf} $0 != $INSTDIR
    SetErrorLevel 1
    Abort
  ${EndIf}
!macroend

!macro NSIS_HOOK_POSTUNINSTALL
  ReadRegStr $0 HKCU "Software\${PRODUCTNAME}" "InstallDir"
  ${If} $0 == $INSTDIR
  ${AndIf} $UpdateMode <> 1
    DeleteRegValue HKCU "Software\${PRODUCTNAME}" "InstallDir"
    ReadRegStr $0 HKCU "${MANUPRODUCTKEY}" ""
    ${If} $0 == $INSTDIR
      DeleteRegValue HKCU "${MANUPRODUCTKEY}" ""
      DeleteRegValue HKCU "${MANUPRODUCTKEY}" "Installer Language"
      DeleteRegKey /ifempty HKCU "${MANUPRODUCTKEY}"
    ${EndIf}
    DeleteRegKey /ifempty HKCU "Software\${PRODUCTNAME}"
    RMDir /r "$LOCALAPPDATA\${BUNDLEID}\EBWebView"
    RMDir "$LOCALAPPDATA\${BUNDLEID}"
  ${EndIf}
!macroend
