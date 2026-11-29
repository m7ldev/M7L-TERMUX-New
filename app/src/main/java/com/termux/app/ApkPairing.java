package com.termux.app;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.Arrays;

/**
 * Pairing key inside the APK, without touching what is signed: the APK Signing Block (v2/v3) is a list of id-value pairs
 * and Android ignores ids it does not know. M7L TERMUX adds one pair when it sends M7L Agent; M7L Agent reads it from
 * its own APK on first start. Same idea as the channel tools Walle / VasDolly.
 */
public final class ApkPairing {
    static final int ID = 0x4d474d31;                       // "MGM1"
    static final byte[] MAGIC = {'A', 'P', 'K', ' ', 'S', 'i', 'g', ' ', 'B', 'l', 'o', 'c', 'k', ' ', '4', '2'};

    private ApkPairing() {}

    static long u32(byte[] b, int o) { return ByteBuffer.wrap(b, o, 4).order(ByteOrder.LITTLE_ENDIAN).getInt() & 0xffffffffL; }
    static long u64(byte[] b, int o) { return ByteBuffer.wrap(b, o, 8).order(ByteOrder.LITTLE_ENDIAN).getLong(); }
    static byte[] le64(long v) { return ByteBuffer.allocate(8).order(ByteOrder.LITTLE_ENDIAN).putLong(v).array(); }
    static byte[] le32(int v) { return ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putInt(v).array(); }

    static int eocd(byte[] a) throws IOException {
        for (int i = a.length - 22; i >= Math.max(0, a.length - 65557); i--)
            if (u32(a, i) == 0x06054b50L && i + 22 + ((a[i + 20] & 255) | (a[i + 21] & 255) << 8) == a.length) return i;
        throw new IOException("not a zip file");
    }

    /** {start of the signing block, offset of the central directory} */
    static int[] block(byte[] a, int e) throws IOException {
        long cd = u32(a, e + 16);
        if (cd < 32 || cd > e || !Arrays.equals(Arrays.copyOfRange(a, (int) cd - 16, (int) cd), MAGIC)) throw new IOException("the APK has no v2 signature");
        long size = u64(a, (int) cd - 24);
        long start = cd - size - 8;
        if (size < 24 || start < 0 || u64(a, (int) start) != size) throw new IOException("bad signing block");
        return new int[]{(int) start, (int) cd};
    }

    /** M7L TERMUX: a copy of the APK that carries value (an older M7L value is replaced). */
    public static byte[] inject(byte[] apk, byte[] value) throws IOException {
        int e = eocd(apk);
        int[] bl = block(apk, e);
        ByteArrayOutputStream pairs = new ByteArrayOutputStream();
        for (int p = bl[0] + 8; p < bl[1] - 24; ) {          // keep the signatures (and any other pair) as they are
            long len = u64(apk, p);
            if (len < 4 || p + 8 + len > bl[1] - 24) throw new IOException("bad signing block entry");
            if ((int) u32(apk, p + 8) != ID) pairs.write(apk, p, (int) (len + 8));
            p += (int) (len + 8);
        }
        pairs.write(le64(4 + value.length));
        pairs.write(le32(ID));
        pairs.write(value);
        long size = pairs.size() + 8 + 16;
        ByteArrayOutputStream out = new ByteArrayOutputStream(apk.length + value.length + 64);
        out.write(apk, 0, bl[0]);                              // the zip entries, untouched
        out.write(le64(size));
        out.write(pairs.toByteArray());
        out.write(le64(size));
        out.write(MAGIC);
        int newCd = out.size();
        out.write(apk, bl[1], e - bl[1]);                      // central directory, untouched
        byte[] end = Arrays.copyOfRange(apk, e, apk.length);
        ByteBuffer.wrap(end).order(ByteOrder.LITTLE_ENDIAN).putInt(16, newCd);   // only the offset of the central directory moves
        out.write(end);
        return out.toByteArray();
    }

    /** M7L Agent: the value inside this APK, or null when there is none. */
    public static byte[] find(byte[] apk) throws IOException {
        int[] bl = block(apk, eocd(apk));
        for (int p = bl[0] + 8; p < bl[1] - 24; ) {
            long len = u64(apk, p);
            if (len < 4 || p + 8 + len > bl[1] - 24) return null;
            if ((int) u32(apk, p + 8) == ID) return Arrays.copyOfRange(apk, p + 12, (int) (p + 8 + len));
            p += (int) (len + 8);
        }
        return null;
    }
}
