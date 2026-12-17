package com.sajupro.app

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Bitmap
import android.os.Build
import android.os.Bundle
import android.webkit.WebChromeClient
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import com.sajupro.app.ui.theme.Theme

private const val PREFS_NAME = "saju_pro_prefs"
private const val KEY_SERVER_URL = "server_url"
private const val EMULATOR_DEFAULT_URL = "http://10.0.2.2:8001"
private const val LAN_DEFAULT_URL = "http://192.168.0.2:8001"

private fun isRunningOnEmulator(): Boolean {
  return Build.FINGERPRINT.startsWith("generic") ||
    Build.FINGERPRINT.lowercase().contains("emulator") ||
    Build.MODEL.contains("Emulator") ||
    Build.MODEL.contains("Android SDK built for") ||
    Build.PRODUCT.contains("sdk") ||
    Build.HARDWARE.contains("ranchu") ||
    Build.HARDWARE.contains("goldfish")
}

class MainActivity : ComponentActivity() {
  override fun onCreate(savedInstanceState: Bundle?) {
    super.onCreate(savedInstanceState)
    enableEdgeToEdge()

    val prefs = getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
    val defaultUrl = if (isRunningOnEmulator()) EMULATOR_DEFAULT_URL else LAN_DEFAULT_URL
    val initialUrl = prefs.getString(KEY_SERVER_URL, defaultUrl) ?: defaultUrl

    setContent {
      Theme {
        Surface(
          modifier = Modifier.fillMaxSize().safeDrawingPadding(),
          color = MaterialTheme.colorScheme.background,
        ) {
          SajuWebAppScreen(
            initialUrl = initialUrl,
            onSaveUrl = { newUrl ->
              prefs.edit().putString(KEY_SERVER_URL, newUrl).apply()
            },
          )
        }
      }
    }
  }
}

@SuppressLint("SetJavaScriptEnabled")
@Composable
private fun SajuWebAppScreen(
  initialUrl: String,
  onSaveUrl: (String) -> Unit,
) {
  var currentUrl by remember { mutableStateOf(initialUrl) }
  var isLoading by remember { mutableStateOf(true) }
  var errorMessage by remember { mutableStateOf<String?>(null) }
  var showUrlDialog by remember { mutableStateOf(false) }
  var urlInput by remember { mutableStateOf(initialUrl) }
  var webViewRef by remember { mutableStateOf<WebView?>(null) }

  BackHandler(enabled = webViewRef?.canGoBack() == true) {
    webViewRef?.goBack()
  }

  Column(modifier = Modifier.fillMaxSize()) {
    // 상단 미니 앱바 (서버 주소 변경 · 새로고침)
    Row(
      modifier = Modifier
        .fillMaxWidth()
        .background(Color(0xFF1B3154))
        .padding(horizontal = 12.dp, vertical = 6.dp),
      verticalAlignment = Alignment.CenterVertically,
      horizontalArrangement = Arrangement.SpaceBetween,
    ) {
      Column {
        Text(
          text = "사주프로 (테스트 앱)",
          color = Color.White,
          fontSize = 15.sp,
          fontWeight = FontWeight.Bold,
        )
        Text(
          text = currentUrl,
          color = Color(0xFFCBD5E1),
          fontSize = 11.sp,
        )
      }
      Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        TextButton(onClick = {
          errorMessage = null
          webViewRef?.reload()
        }) {
          Text("새로고침", color = Color(0xFFFFD97D), fontSize = 12.sp)
        }
        TextButton(onClick = {
          urlInput = currentUrl
          showUrlDialog = true
        }) {
          Text("서버설정", color = Color.White, fontSize = 12.sp)
        }
      }
    }

    if (isLoading) {
      LinearProgressIndicator(modifier = Modifier.fillMaxWidth())
    }

    Box(modifier = Modifier.weight(1f).fillMaxWidth()) {
      AndroidView(
        modifier = Modifier.fillMaxSize(),
        factory = { context ->
          WebView(context).apply {
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            settings.databaseEnabled = true
            settings.loadWithOverviewMode = true
            settings.useWideViewPort = true
            settings.cacheMode = WebSettings.LOAD_DEFAULT
            webChromeClient = WebChromeClient()
            webViewClient = object : WebViewClient() {
              override fun onPageStarted(view: WebView?, url: String?, favicon: Bitmap?) {
                isLoading = true
                errorMessage = null
              }

              override fun onPageFinished(view: WebView?, url: String?) {
                isLoading = false
              }

              override fun onReceivedError(
                view: WebView?,
                request: WebResourceRequest?,
                error: WebResourceError?,
              ) {
                if (request?.isForMainFrame == true) {
                  isLoading = false
                  errorMessage = "서버에 연결할 수 없습니다 (${error?.description ?: "네트워크 오류"}).\nPC와 스마트폰이 같은 Wi-Fi에 연결되어 있는지, PC 서버(8001 포트)가 실행 중인지 확인해 주세요."
                }
              }
            }
            webViewRef = this
            loadUrl(currentUrl)
          }
        },
        update = { webViewRef = it },
      )

      if (errorMessage != null) {
        Column(
          modifier = Modifier
            .fillMaxSize()
            .background(Color(0xFFF6F7FB))
            .padding(24.dp),
          verticalArrangement = Arrangement.Center,
          horizontalAlignment = Alignment.CenterHorizontally,
        ) {
          Text(
            text = "서버 연결 안내",
            fontSize = 18.sp,
            fontWeight = FontWeight.Bold,
            color = Color(0xFF1B3154),
          )
          Spacer(modifier = Modifier.height(10.dp))
          Text(
            text = errorMessage ?: "",
            fontSize = 13.sp,
            color = Color(0xFF475569),
          )
          Spacer(modifier = Modifier.height(18.dp))
          Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            Button(onClick = {
              errorMessage = null
              webViewRef?.loadUrl(currentUrl)
            }) {
              Text("다시 연결")
            }
            OutlinedButton(onClick = {
              urlInput = currentUrl
              showUrlDialog = true
            }) {
              Text("서버 주소 변경")
            }
          }
        }
      }
    }
  }

  if (showUrlDialog) {
    AlertDialog(
      onDismissRequest = { showUrlDialog = false },
      title = { Text("사주 서버 주소 설정") },
      text = {
        Column {
          Text(
            text = "· 에뮬레이터: $EMULATOR_DEFAULT_URL\n· 같은 Wi-Fi 폰: $LAN_DEFAULT_URL",
            fontSize = 12.sp,
            color = Color(0xFF64748B),
          )
          Spacer(modifier = Modifier.height(10.dp))
          OutlinedTextField(
            value = urlInput,
            onValueChange = { urlInput = it },
            singleLine = true,
            label = { Text("서버 URL") },
          )
        }
      },
      confirmButton = {
        Button(onClick = {
          val cleaned = urlInput.trim().trimEnd('/')
          if (cleaned.startsWith("http://") || cleaned.startsWith("https://")) {
            currentUrl = cleaned
            onSaveUrl(cleaned)
            errorMessage = null
            webViewRef?.loadUrl(cleaned)
          }
          showUrlDialog = false
        }) {
          Text("저장 및 연결")
        }
      },
      dismissButton = {
        TextButton(onClick = { showUrlDialog = false }) {
          Text("취소")
        }
      },
    )
  }
}
