[app]

title = RENAN AI V3
package.name = renanai
package.domain = org.renan

source.dir = .
source.include_exts = py,json,png,jpg,kv

version = 3.0

requirements = python3,kivy,requests

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.accept_sdk_license = True

android.api = 35
android.build_tools_version = 35.0.0
android.sdk_path = /usr/local/lib/android/sdk
android.skip_update = True
android.minapi = 23
android.archs = arm64-v8a

android.allow_backup = False

[buildozer]

log_level = 2
warn_on_root = 1
