package com.github.mytv.core.data.repositories.git.parser

import android.os.Build
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import com.github.mytv.core.data.entities.git.GitRelease
import com.github.mytv.core.data.utils.Globals

/**
 * github发行版解析
 *
 * 适配版：检测更新指向适配版自己的 GitHub 仓库，资产按当前 ABI + 构建变体挑选
 * （与 Gitee 解析器同一套规则），不再写死资产下标。
 */
class GithubGitReleaseParser : GitReleaseParser {
    override fun isSupport(url: String): Boolean {
        return url.contains("github.com")
    }

    override suspend fun parse(data: String, assetTag: String): GitRelease {
        val jsonElement = Globals.json.parseToJsonElement(data)
        // 判断 JSON 是数组还是对象
        val json = if (jsonElement is kotlinx.serialization.json.JsonArray) {
            jsonElement[0].jsonObject
        } else {
            // 如果是对象，直接使用
            jsonElement.jsonObject
        }
        val arch = Build.SUPPORTED_ABIS.firstOrNull() ?: "unknown"
        // 不同变体的包名不同，必须下载同变体的 APK，否则安装时包名校验不通过。
        val variant = assetTag.ifBlank { "original" }
        val assets = json.getValue("assets").jsonArray
        fun assetName(asset: JsonElement): String =
            runCatching { asset.jsonObject["name"]?.jsonPrimitive?.content }.getOrNull().orEmpty()
        val asset = assets.firstOrNull {
            val name = assetName(it)
            name.endsWith(".apk", ignoreCase = true) &&
                name.contains(arch, ignoreCase = true) &&
                name.contains(variant, ignoreCase = true)
        }?.jsonObject ?: assets.firstOrNull {
            val name = assetName(it)
            name.endsWith(".apk", ignoreCase = true) &&
                name.contains(variant, ignoreCase = true) &&
                name.contains("-all-", ignoreCase = true)
        }?.jsonObject ?: assets.firstOrNull {
            val name = assetName(it)
            name.endsWith(".apk", ignoreCase = true) &&
                name.contains(variant, ignoreCase = true)
        }?.jsonObject ?: throw Exception("No suitable download URL found for $variant/$arch")
        val assetName = assetName(asset)
        val downloadUrl = asset["browser_download_url"]!!.jsonPrimitive.content
        val body = runCatching { json["body"]?.jsonPrimitive?.content }.getOrNull().orEmpty()
        val checksum = ReleaseAssetMetadata.checksum(body, assetName, asset)
        return GitRelease(
            version = json.getValue("tag_name").jsonPrimitive.content.removePrefix("v").removePrefix("V"),
            downloadUrl = downloadUrl,
            description = ReleaseAssetMetadata.description(body),
            apkSize = checksum.size,
            sha256 = checksum.sha256,
        )
    }
}
