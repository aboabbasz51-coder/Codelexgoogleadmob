import os, re

APP_ID = "com.abbas.codelex"
USE_TEST = os.environ.get("USE_TEST_ADS", "true").lower() == "true"

if USE_TEST:
    ADMOB_APP = "ca-app-pub-3940256099942544~3347511713"
    BANNER = "ca-app-pub-3940256099942544/6300978111"
else:
    ADMOB_APP = "ca-app-pub-1913953050604249~1695871680"
    BANNER = "ca-app-pub-1913953050604249/1459058809"

# 1) MainActivity: native banner at the bottom
java_dir = "android/app/src/main/java/" + APP_ID.replace(".", "/")
os.makedirs(java_dir, exist_ok=True)
with open(java_dir + "/MainActivity.java", "w") as f:
    f.write(f'''package {APP_ID};

import android.os.Bundle;
import android.view.Gravity;
import android.widget.FrameLayout;
import com.getcapacitor.BridgeActivity;
import com.google.android.gms.ads.AdRequest;
import com.google.android.gms.ads.AdSize;
import com.google.android.gms.ads.AdView;
import com.google.android.gms.ads.MobileAds;

public class MainActivity extends BridgeActivity {{
    @Override
    public void onCreate(Bundle savedInstanceState) {{
        super.onCreate(savedInstanceState);
        MobileAds.initialize(this, status -> {{}});

        float density = getResources().getDisplayMetrics().density;
        getBridge().getWebView().setPadding(0, 0, 0, (int) (50 * density));

        AdView adView = new AdView(this);
        adView.setAdUnitId("{BANNER}");
        adView.setAdSize(AdSize.BANNER);
        FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.WRAP_CONTENT,
            FrameLayout.LayoutParams.WRAP_CONTENT,
            Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL);
        addContentView(adView, lp);
        adView.loadAd(new AdRequest.Builder().build());
    }}
}}
''')

# 2) Manifest: AdMob app id
mpath = "android/app/src/main/AndroidManifest.xml"
m = open(mpath).read()
meta = f'<meta-data android:name="com.google.android.gms.ads.APPLICATION_ID" android:value="{ADMOB_APP}"/>\n        '
if "APPLICATION_ID" not in m:
    m = m.replace("<activity", meta + "<activity", 1)
open(mpath, "w").write(m)

# 3) Gradle: AdMob SDK
gpath = "android/app/build.gradle"
g = open(gpath).read()
dep = "    implementation 'com.google.android.gms:play-services-ads:23.6.0'\n"
if "play-services-ads" not in g:
    g = re.sub(r"dependencies\s*\{\n", lambda mo: mo.group(0) + dep, g, count=1)
open(gpath, "w").write(g)

print("Patched. Test ads:", USE_TEST)
