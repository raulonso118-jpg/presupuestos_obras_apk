[app]
title = Presupuestos Arquitecto
package.name = presupuestosobras
package.domain = com.raulonso
source.dir = .
source.include_exts = py,kv,png,jpg,svg
icon.filename = assets/icono_presupuestos.png
presplash.filename = assets/portada_presupuestos.png
version = 0.2.0
requirements = python3,kivy==2.3.0
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.ndk = 25b
android.ndk_api = 24
p4a.branch = v2024.01.21
android.minapi = 24
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
