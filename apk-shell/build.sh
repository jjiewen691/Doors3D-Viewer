#!/bin/bash
set -e
ROOT=/home/user/Doubao/chats/33448066049296898/doors3d_apk
SDK=$ROOT/../apkbuild/android-sdk
JAVA_HOME=$ROOT/../apkbuild/jdk-17.0.20.1+1
export PATH=$JAVA_HOME/bin:$PATH
BT=$SDK/build-tools/34.0.0
PLATFORM=$SDK/platforms/android-34/android.jar
OUT=$ROOT/out
rm -rf $OUT && mkdir -p $OUT/compiled $OUT/classes

echo "== aapt2 compile =="
$BT/aapt2 compile --dir $ROOT/res -o $OUT/compiled/

echo "== aapt2 link =="
$BT/aapt2 link -o $OUT/base.apk -I $PLATFORM --manifest $ROOT/AndroidManifest.xml \
  --auto-add-overlay $(find $OUT/compiled -name '*.flat') \
  --java $OUT/gen --min-sdk-version 21 --target-sdk-version 34

echo "== javac =="
javac -source 8 -target 8 -nowarn -bootclasspath $PLATFORM \
  -d $OUT/classes $(find $OUT/gen -name '*.java') $(find $ROOT/src -name '*.java')

echo "== d8 =="
$BT/d8 --release --lib $PLATFORM --output $OUT $(find $OUT/classes -name '*.class')

echo "== 打包 assets + dex =="
cd $OUT && cp base.apk unsigned.apk
cd $ROOT && zip -q -r $OUT/unsigned.apk assets
cd $OUT && zip -q unsigned.apk classes.dex
$BT/zipalign -f 4 unsigned.apk aligned.apk

echo "== 签名 =="
KS=$ROOT/doors3d.keystore
if [ ! -f $KS ]; then
  keytool -genkeypair -v -keystore $KS -alias doors3d \
    -keyalg RSA -keysize 2048 -validity 10000 \
    -storepass doors3d123 -keypass doors3d123 \
    -dname "CN=Doors3D,O=Doors3D,C=CN" >/dev/null 2>&1
fi
$BT/apksigner sign --ks $KS --ks-pass pass:doors3d123 --key-pass pass:doors3d123 \
  --out "$ROOT/../Doors3D大屏版.apk" aligned.apk
ls -lh "$ROOT/../Doors3D大屏版.apk"
echo "BUILD OK"
