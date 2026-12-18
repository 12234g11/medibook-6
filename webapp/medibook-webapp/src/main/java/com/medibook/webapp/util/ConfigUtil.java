package com.medibook.webapp.util;

import java.io.IOException;
import java.io.InputStream;
import java.util.Properties;

/** Reads config.properties, the single place for service URLs and the team number. */
public final class ConfigUtil {

    private static final Properties PROPS = new Properties();

    static {
        try (InputStream in = ConfigUtil.class.getClassLoader().getResourceAsStream("config.properties")) {
            if (in == null) {
                throw new IllegalStateException("config.properties is missing");
            }
            PROPS.load(in);
        } catch (IOException e) {
            throw new IllegalStateException("config.properties could not be read", e);
        }
    }

    private ConfigUtil() {
    }

    public static String get(String key) {
        String value = PROPS.getProperty(key);
        if (value == null || value.trim().isEmpty()) {
            throw new IllegalStateException("Missing setting in config.properties: " + key);
        }
        return value.trim();
    }

    /** Base URL of a service, without a trailing slash. */
    public static String serviceUrl(String key) {
        return get(key).replaceAll("/+$", "");
    }

    public static String getClinicName() {
        return "MediBook-" + get("team.number");
    }
}
