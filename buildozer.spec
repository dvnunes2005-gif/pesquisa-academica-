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
android.api = 33
android.build_tools_version = 34.0.0
android.minapi = 21
android.archs = arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1
