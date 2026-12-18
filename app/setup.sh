#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
flutter create --org in.canesync --project-name cane_app --platforms android,ios . >/dev/null
m=android/app/src/main/AndroidManifest.xml
grep -q ACCESS_FINE_LOCATION $m || sed -i.bak 's#<application#<uses-permission android:name="android.permission.INTERNET"/>\n    <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/>\n    <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION"/>\n    <application android:usesCleartextTraffic="true"#' $m
rm -f $m.bak
p=ios/Runner/Info.plist
grep -q NSLocationWhenInUseUsageDescription $p || sed -i.bak 's#<dict>#<dict>\n\t<key>NSLocationWhenInUseUsageDescription</key>\n\t<string>Used to find your farm on the map</string>#' $p
rm -f $p.bak
g=android/app/build.gradle.kts
[ -f $g ] && sed -i.bak 's/minSdk = flutter.minSdkVersion/minSdk = 21/' $g && rm -f $g.bak
g=android/app/build.gradle
[ -f $g ] && sed -i.bak 's/minSdkVersion flutter.minSdkVersion/minSdkVersion 21/' $g && rm -f $g.bak
flutter pub get
