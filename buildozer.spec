[app]
title = Pesquisa Academica
package.name = pesquisaacademica
package.domain = org.pesquisa
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3,kivy,requests,certifi,chardet,idna,urllib3
orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 31
android.build_tools_version = 30.0.3
android.accept_sdk_license = True
android.minapi = 21
android.archs = arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1
