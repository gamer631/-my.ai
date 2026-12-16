package com.mya.assistant

import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

/**
 * Minimal HTTPS client for the existing MyAI FastAPI backend.
 * API credentials and bearer tokens are kept out of source code.
 */
object MyAiApi {
    private fun endpoint(baseUrl: String, path: String): URL {
        val base = baseUrl.trim().trimEnd('/')
        require(base.startsWith("https://") || base.startsWith("http://127.0.0.1") ||
            base.startsWith("http://localhost") || base.startsWith("http://10.0.2.2") ||
            base.startsWith("http://192.168.") || base.startsWith("http://10.") ||
            base.startsWith("http://172.16.") || base.startsWith("http://172.17.") ||
            base.startsWith("http://172.18.") || base.startsWith("http://172.19.") ||
            base.startsWith("http://172.2") || base.startsWith("http://172.30.") ||
            base.startsWith("http://172.31.")) {
            "Use HTTPS for public servers. HTTP is allowed only for local/private development hosts."
        }
        return URL("$base$path")
    }

    private fun post(baseUrl: String, path: String, body: JSONObject, token: String? = null): JSONObject {
        val connection = endpoint(baseUrl, path).openConnection() as HttpURLConnection
        try {
            connection.requestMethod = "POST"
            connection.connectTimeout = 15_000
            connection.readTimeout = 120_000
            connection.doOutput = true
            connection.setRequestProperty("Content-Type", "application/json; charset=utf-8")
            connection.setRequestProperty("Accept", "application/json")
            if (!token.isNullOrBlank()) connection.setRequestProperty("Authorization", "Bearer $token")
            connection.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
            val code = connection.responseCode
            val stream = if (code in 200..299) connection.inputStream else connection.errorStream
            val raw = stream?.bufferedReader(Charsets.UTF_8)?.use { it.readText() }.orEmpty()
            val json = try { JSONObject(raw) } catch (_: Exception) { JSONObject() }
            if (code !in 200..299) {
                throw IllegalStateException(json.optString("detail").ifBlank { "Server request failed ($code)." })
            }
            return json
        } finally {
            connection.disconnect()
        }
    }

    fun authenticate(baseUrl: String, username: String, password: String, createAccount: Boolean): Pair<String, String> {
        val body = JSONObject().put("username", username).put("password", password)
        val response = post(baseUrl, if (createAccount) "/register" else "/login", body)
        val token = response.optString("token")
        val name = response.optJSONObject("user")?.optString("username").orEmpty()
        if (token.isBlank()) throw IllegalStateException("The server did not return an access token.")
        return token to name
    }

    fun chat(baseUrl: String, token: String, message: String): String {
        val body = JSONObject().put("message", message).put("category", "auto")
        return post(baseUrl, "/chat", body, token).optString("answer").ifBlank {
            "The AI server returned an empty answer."
        }
    }
}
