package com.flatlinedixie.security

import android.content.Context
import android.content.pm.ApplicationInfo
import android.content.pm.PackageManager

object AppAudit {
    fun getInstalledApps(context: Context): List<AppInfo> {
        val pm = context.packageManager
        val apps = mutableListOf<AppInfo>()

        try {
            val installedApps = pm.getInstalledApplications(PackageManager.GET_META_DATA)
            
            for (appInfo in installedApps) {
                // Skip system apps unless they have suspicious permissions
                if (appInfo.flags and ApplicationInfo.FLAG_SYSTEM != 0) {
                    continue
                }

                val packageInfo = pm.getPackageInfo(appInfo.packageName, PackageManager.GET_PERMISSIONS)
                val permissions = packageInfo.requestedPermissions?.toList() ?: emptyList()
                
                val hasSuspiciousPermissions = checkSuspiciousPermissions(permissions)
                val riskLevel = calculateRiskLevel(permissions)

                apps.add(
                    AppInfo(
                        name = appInfo.loadLabel(pm).toString(),
                        packageName = appInfo.packageName,
                        permissions = permissions,
                        hasSuspiciousPermissions = hasSuspiciousPermissions,
                        riskLevel = riskLevel
                    )
                )
            }
        } catch (e: Exception) {
            // Handle error gracefully
        }

        return apps.sortedByDescending { it.riskLevel }
    }

    private fun checkSuspiciousPermissions(permissions: List<String>): Boolean {
        val suspiciousPermissions = setOf(
            "android.permission.CAMERA",
            "android.permission.RECORD_AUDIO",
            "android.permission.ACCESS_FINE_LOCATION",
            "android.permission.READ_CONTACTS",
            "android.permission.READ_SMS",
            "android.permission.CALL_PHONE",
            "android.permission.WRITE_EXTERNAL_STORAGE",
            "android.permission.SYSTEM_ALERT_WINDOW",
            "android.permission.DEVICE_ADMIN"
        )

        return permissions.any { it in suspiciousPermissions }
    }

    private fun calculateRiskLevel(permissions: List<String>): String {
        val highRiskPermissions = setOf(
            "android.permission.CAMERA",
            "android.permission.RECORD_AUDIO",
            "android.permission.ACCESS_FINE_LOCATION",
            "android.permission.READ_CONTACTS",
            "android.permission.READ_SMS"
        )

        val mediumRiskPermissions = setOf(
            "android.permission.ACCESS_COARSE_LOCATION",
            "android.permission.READ_EXTERNAL_STORAGE",
            "android.permission.WRITE_EXTERNAL_STORAGE"
        )

        val highRiskCount = permissions.count { it in highRiskPermissions }
        val mediumRiskCount = permissions.count { it in mediumRiskPermissions }

        return when {
            highRiskCount >= 3 -> "Critical"
            highRiskCount >= 1 -> "High"
            mediumRiskCount >= 2 -> "Medium"
            else -> "Low"
        }
    }
}
