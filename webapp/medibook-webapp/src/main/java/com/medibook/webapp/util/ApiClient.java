package com.medibook.webapp.util;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParseException;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

/** The one place where the web app calls the Flask services. */
public final class ApiClient {

    public static final String UNAVAILABLE_MESSAGE
            = "This service is temporarily unavailable, please try again.";

    private static final HttpClient HTTP_CLIENT = HttpClient.newBuilder()
            .version(HttpClient.Version.HTTP_1_1)
            .connectTimeout(Duration.ofSeconds(3))
            .build();
    private static final Gson GSON = new Gson();

    private ApiClient() {
    }

    public static JsonObject getObject(String url) throws ApiException {
        return asObject(send(request(url).GET()));
    }

    public static JsonArray getArray(String url) throws ApiException {
        JsonElement body = send(request(url).GET());
        if (!body.isJsonArray()) {
            throw invalidReply();
        }
        return body.getAsJsonArray();
    }

    public static JsonObject postObject(String url, JsonObject payload) throws ApiException {
        HttpRequest.Builder builder = request(url)
                .header("Content-Type", "application/json; charset=UTF-8")
                .POST(HttpRequest.BodyPublishers.ofString(GSON.toJson(payload), StandardCharsets.UTF_8));
        return asObject(send(builder));
    }

    public static JsonObject putObject(String url) throws ApiException {
        HttpRequest.Builder builder = request(url)
                .PUT(HttpRequest.BodyPublishers.noBody());
        return asObject(send(builder));
    }

    public static JsonObject putJsonObject(String url, JsonObject payload) throws ApiException {
        HttpRequest.Builder builder = request(url)
                .header("Content-Type", "application/json; charset=UTF-8")
                .PUT(HttpRequest.BodyPublishers.ofString(GSON.toJson(payload), StandardCharsets.UTF_8));
        return asObject(send(builder));
    }

    private static HttpRequest.Builder request(String url) {
        return HttpRequest.newBuilder()
                .uri(URI.create(url))
                .timeout(Duration.ofSeconds(10))
                .header("Accept", "application/json");
    }

    /** Sends the request and checks the HTTP status of the reply. */
    private static JsonElement send(HttpRequest.Builder builder) throws ApiException {
        HttpResponse<String> response;
        try {
            response = HTTP_CLIENT.send(builder.build(),
                    HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
        } catch (IOException e) {
            // Connection refused or timed out: the service is down.
            throw new ApiException(503, UNAVAILABLE_MESSAGE);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new ApiException(503, UNAVAILABLE_MESSAGE);
        }

        int status = response.statusCode();
        JsonElement body = parse(response.body());

        if (status >= 200 && status < 300) {
            if (body == null) {
                throw invalidReply();
            }
            return body;
        }
        throw new ApiException(status, errorMessage(body, status));
    }

    private static JsonElement parse(String text) {
        if (text == null || text.trim().isEmpty()) {
            return null;
        }
        try {
            return JsonParser.parseString(text);
        } catch (JsonParseException e) {
            return null;
        }
    }

    /** Reads error.message from the team error format: {"error": {"code", "message"}}. */
    private static String errorMessage(JsonElement body, int status) {
        if (body != null && body.isJsonObject()) {
            JsonElement error = body.getAsJsonObject().get("error");
            if (error != null && error.isJsonObject()) {
                JsonElement message = error.getAsJsonObject().get("message");
                if (message != null && message.isJsonPrimitive()) {
                    return message.getAsString();
                }
            }
        }
        return "The request could not be completed (status " + status + ").";
    }

    private static JsonObject asObject(JsonElement body) throws ApiException {
        if (!body.isJsonObject()) {
            throw invalidReply();
        }
        return body.getAsJsonObject();
    }

    private static ApiException invalidReply() {
        return new ApiException(502, "The service sent a reply that could not be read.");
    }
}
