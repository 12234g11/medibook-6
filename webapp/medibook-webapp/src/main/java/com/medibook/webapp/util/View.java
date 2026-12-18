package com.medibook.webapp.util;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.math.BigDecimal;
import java.math.RoundingMode;

/** Small helpers for preparing and displaying values. */
public final class View {

    private View() {
    }

    /** Escapes a value before it is written into HTML. */
    public static String escape(Object value) {
        if (value == null) {
            return "";
        }
        return value.toString()
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace("\"", "&quot;")
                .replace("'", "&#39;");
    }

    /** A JSON field as text, or an empty string when it is missing or null. */
    public static String text(JsonObject object, String key) {
        JsonElement value = object.get(key);
        return value == null || value.isJsonNull() ? "" : value.getAsString();
    }

    /** Money with 2 decimals and the currency, for example "135.00 EGP". */
    public static String money(JsonObject object, String key) {
        String value = text(object, key);
        if (value.isEmpty()) {
            return "";
        }
        return new BigDecimal(value).setScale(2, RoundingMode.HALF_UP).toPlainString() + " EGP";
    }
}
