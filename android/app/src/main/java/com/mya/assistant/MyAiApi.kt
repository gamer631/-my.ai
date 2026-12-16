package com.mya.assistant

import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

data class MyAiChatResult(val answer: String, val conversationId: Int)
data class MyAiConversation(val id: Int, val title: String)
data class MyAiStoredMessage(val role: String, val content: String)

/** HTTPS client for the authenticated MyAI FastAPI backend. */
object MyAiApi {
    private fun endpoint(baseUrl: String, path: String): URL {
        val base = baseUrl.trim().trimEnd('/')
        val parsed = try { URL(base) } catch (_: Exception) {
            throw IllegalArgumentException("Enter a valid server URL.")
        }
        require(parsed.protocol == "https") { "Use an HTTPS URL for the MyAI server." }
        return URL("$base$path")
    }

    private fun request(
        baseUrl: String,
        path: String,
        method: String,
        body: JSONObject? = null,
        token: String? = null
    ): JSONObject {
        val connection = endpoint(baseUrl, path).openConnection() as HttpURLConnection
        try {
            connection.requestMethod = method
            connection.connectTimeout = 15_000
            connection.readTimeout = 120_000
            connection.setRequestProperty("Accept", "application/json")
            if (!token.isNullOrBlank()) connection.setRequestProperty("Authorization", "Bearer $token")
            if (body != null) {
                connection.doOutput = true
                connection.setRequestProperty("Content-Type", "application/json; charset=utf-8")
                connection.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
            }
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
        val response = request(baseUrl, if (createAccount) "/register" else "/login", "POST", body)
        val token = response.optString("token")
        val name = response.optJSONObject("user")?.optString("username").orEmpty()
        if (token.isBlank()) throw IllegalStateException("The server did not return an access token.")
        return token to name
    }

    fun logout(baseUrl: String, token: String) {
        request(baseUrl, "/logout", "POST", JSONObject(), token)
    }

    fun chat(baseUrl: String, token: String, message: String, conversationId: Int?): MyAiChatResult {
        val body = JSONObject().put("message", message).put("category", "auto")
        if (conversationId != null) body.put("conversation_id", conversationId)
        val response = request(baseUrl, "/chat", "POST", body, token)
        return MyAiChatResult(
            response.optString("answer").ifBlank { "The AI server returned an empty answer." },
            response.optInt("conversation_id")
        )
    }

    fun conversations(baseUrl: String, token: String): List<MyAiConversation> {
        val data = request(baseUrl, "/conversations", "GET", token = token).optJSONArray("items")
        // FastAPI returns a top-level JSON array; handled by getArray() below instead.
        return data?.let { parseConversations(it) } ?: parseConversations(lastArrayResponse)
    }

    private var lastArrayResponse: JSONArray = JSONArray()

    private fun parseConversations(array: JSONArray): List<MyAiConversation> =
        (0 until array.length()).mapNotNull { index ->
            val item = array.optJSONObject(index) ?: return@mapNotNull null
            val id = item.optInt("id")
            if (id <= 0) null else MyAiConversation(id, item.optString("title", "Conversation"))
        }

    private fun getArray(baseUrl: String, path: String, token: String): JSONArray {
        val connection = endpoint(baseUrl, path).openConnection() as HttpURLConnection
        try {
            connection.requestMethod = "GET"
            connection.connectTimeout = 15_000
            connection.readTimeout = 30_000
            connection.setRequestProperty("Accept", "application/json")
            connection.setRequestProperty("Authorization", "Bearer $token")
            val code = connection.responseCode
            val stream = if (code in 200..299) connection.inputStream else connection.errorStream
            val raw = stream?.bufferedReader(Charsets.UTF_8)?.use { it.readText() }.orEmpty()
            if (code !in 200..299) {
                val error = try { JSONObject(raw).optString("detail") } catch (_: Exception) { "" }
                throw IllegalStateException(error.ifBlank { "Server request failed ($code)." })
            }
            return JSONArray(raw)
        } finally { connection.disconnect() }
    }

    fun loadConversations(baseUrl: String, token: String): List<MyAiConversation> =
        parseConversations(getArray(baseUrl, "/conversations", token))

    fun loadConversation(baseUrl: String, token: String, id: Int): List<MyAiStoredMessage> {
        val array = getArray(baseUrl, "/conversations/$id", token)
        return (0 until array.length()).mapNotNull { index ->
            val item = array.optJSONObject(index) ?: return@mapNotNull null
            val role = item.optString("role")
            if (role !in setOf("user", "assistant")) null
            else MyAiStoredMessage(if (role == "assistant") "MyAI" else "You", item.optString("content"))
        }
    }

    fun deleteConversation(baseUrl: String, token: String, id: Int) {
        request(baseUrl, "/conversations/$id", "DELETE", token = token)
    }
}
