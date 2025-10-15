package com.flatlinedixie.security

import android.content.Context
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.net.VpnService
import android.os.Build

object NetworkMonitor {
    fun getNetworkType(context: Context): String {
        val cm = context.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            val network = cm.activeNetwork ?: return "No Connection"
            val caps = cm.getNetworkCapabilities(network) ?: return "Unknown"
            return when {
                caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) -> "WiFi"
                caps.hasTransport(NetworkCapabilities.TRANSPORT_CELLULAR) -> "Cellular"
                caps.hasTransport(NetworkCapabilities.TRANSPORT_VPN) -> "VPN"
                else -> "Other"
            }
        } else {
            val info = cm.activeNetworkInfo ?: return "No Connection"
            return if (info.isConnected) info.typeName else "Disconnected"
        }
    }

    fun getNetworkStatus(context: Context): NetworkStatus {
        val cm = context.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
        val recommendations = mutableListOf<String>()
        var isSecure = true
        var hasSecurityIssues = false
        var hasVpn = false

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            val network = cm.activeNetwork
            val caps = cm.getNetworkCapabilities(network)

            val networkType = when {
                caps?.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) == true -> {
                    // Check if WiFi is secure
                    if (!caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_NOT_RESTRICTED)) {
                        recommendations.add("WiFi network may have restrictions")
                    }
                    "WiFi"
                }
                caps?.hasTransport(NetworkCapabilities.TRANSPORT_CELLULAR) == true -> "Cellular"
                caps?.hasTransport(NetworkCapabilities.TRANSPORT_VPN) == true -> {
                    hasVpn = true
                    "VPN"
                }
                else -> "No Connection"
            }

            // Check for VPN
            if (!hasVpn && networkType == "WiFi") {
                recommendations.add("Consider using VPN on public WiFi")
                hasSecurityIssues = true
                isSecure = false
            }

            // Check for metered connection
            if (caps?.hasCapability(NetworkCapabilities.NET_CAPABILITY_NOT_METERED) == false) {
                recommendations.add("Using metered connection - monitor data usage")
            }

            return NetworkStatus(
                type = networkType,
                isSecure = isSecure,
                hasVpn = hasVpn,
                hasSecurityIssues = hasSecurityIssues,
                recommendations = recommendations
            )
        }

        return NetworkStatus(
            type = "Unknown",
            isSecure = false,
            hasVpn = false,
            hasSecurityIssues = true,
            recommendations = listOf("Update to Android 6.0+ for better network security")
        )
    }

    fun isVpnActive(context: Context): Boolean {
        return try {
            val cm = context.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                val network = cm.activeNetwork
                val caps = cm.getNetworkCapabilities(network)
                caps?.hasTransport(NetworkCapabilities.TRANSPORT_VPN) == true
            } else {
                false
            }
        } catch (e: Exception) {
            false
        }
    }
}
