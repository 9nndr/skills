import android.content.ClipData;
import android.os.IBinder;
import java.lang.reflect.Method;
import java.util.Base64;

/**
 * Puts text on the device clipboard from the adb shell, so ui_drive.py can paste text that `input text` cannot type
 * (anything outside ASCII). Run with app_process; the argument is the text in base64 (UTF-8).
 *
 *   CLASSPATH=/data/local/tmp/ui_drive_clip.dex app_process / Clip <base64>
 *
 * IClipboard.setPrimaryClip has changed its parameters across Android versions (package, attribution tag, user id,
 * device id), so the call fills them by type: the first String is the shell's package, other Strings are null, ints 0.
 */
public class Clip {
    public static void main(String[] args) throws Exception {
        String text = new String(Base64.getDecoder().decode(args[0]), "UTF-8");
        IBinder binder = (IBinder) Class.forName("android.os.ServiceManager")
                .getMethod("getService", String.class).invoke(null, "clipboard");
        Object clipboard = Class.forName("android.content.IClipboard$Stub")
                .getMethod("asInterface", IBinder.class).invoke(null, binder);
        ClipData clip = ClipData.newPlainText(null, text);
        for (Method m : clipboard.getClass().getMethods()) {
            if (!m.getName().equals("setPrimaryClip")) continue;
            Class<?>[] types = m.getParameterTypes();
            Object[] values = new Object[types.length];
            boolean packageSet = false;
            for (int i = 0; i < types.length; i++) {
                if (types[i] == ClipData.class) values[i] = clip;
                else if (types[i] == String.class) { values[i] = packageSet ? null : "com.android.shell"; packageSet = true; }
                else if (types[i] == int.class) values[i] = 0;
                else throw new IllegalStateException("unexpected parameter " + types[i]);
            }
            m.invoke(clipboard, values);
            System.out.println("ok");
            return;
        }
        throw new IllegalStateException("setPrimaryClip not found");
    }
}
