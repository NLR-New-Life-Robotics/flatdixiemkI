package com.flatlinedixie.security

import android.content.Context
import android.content.pm.PackageManager
import android.content.pm.PermissionInfo
import android.os.Build

object PermissionAudit {
    fun getGrantedPermissions(context: Context): List<String> {
        val pm = context.packageManager
        val packageName = context.packageName
        val permissions = mutableListOf<String>()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            val info = pm.getPackageInfo(packageName, PackageManager.GET_PERMISSIONS)
            info.requestedPermissions?.forEach { perm ->
                if (context.checkSelfPermission(perm) == PackageManager.PERMISSION_GRANTED) {
                    permissions.add(perm)
                }
            }
        }
        return permissions
    }

    fun getPermissionAnalysis(context: Context): List<com.flatlinedixie.security.PermissionInfo> {
        val pm = context.packageManager
        val packageName = context.packageName
        val permissionInfoList = mutableListOf<com.flatlinedixie.security.PermissionInfo>()

        try {
            val packageInfo = pm.getPackageInfo(packageName, PackageManager.GET_PERMISSIONS)
            packageInfo.requestedPermissions?.forEachIndexed { index, permission ->
                val isGranted = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                    context.checkSelfPermission(permission) == PackageManager.PERMISSION_GRANTED
                } else {
                    true // Pre-M permissions are granted at install time
                }

                val isDangerous = isDangerousPermission(permission)
                val description = getPermissionDescription(permission)

                permissionInfoList.add(
                    com.flatlinedixie.security.PermissionInfo(
                        name = permission,
                        isGranted = isGranted,
                        isDangerous = isDangerous,
                        description = description
                    )
                )
            }
        } catch (e: Exception) {
            // Handle error gracefully
        }

        return permissionInfoList
    }

    private fun isDangerousPermission(permission: String): Boolean {
        val dangerousPermissions = setOf(
            "android.permission.CAMERA",
            "android.permission.RECORD_AUDIO",
            "android.permission.ACCESS_FINE_LOCATION",
            "android.permission.ACCESS_COARSE_LOCATION",
            "android.permission.READ_CONTACTS",
            "android.permission.WRITE_CONTACTS",
            "android.permission.READ_SMS",
            "android.permission.SEND_SMS",
            "android.permission.READ_PHONE_STATE",
            "android.permission.CALL_PHONE",
            "android.permission.READ_EXTERNAL_STORAGE",
            "android.permission.WRITE_EXTERNAL_STORAGE",
            "android.permission.ACCESS_BACKGROUND_LOCATION"
        )
        return dangerousPermissions.contains(permission)
    }

    private fun getPermissionDescription(permission: String): String {
        return when (permission) {
            "android.permission.CAMERA" -> "Access camera for photos/videos"
            "android.permission.RECORD_AUDIO" -> "Record audio using microphone"
            "android.permission.ACCESS_FINE_LOCATION" -> "Access precise location (GPS)"
            "android.permission.ACCESS_COARSE_LOCATION" -> "Access approximate location"
            "android.permission.READ_CONTACTS" -> "Read contact information"
            "android.permission.WRITE_CONTACTS" -> "Modify contact information"
            "android.permission.READ_SMS" -> "Read SMS messages"
            "android.permission.SEND_SMS" -> "Send SMS messages"
            "android.permission.READ_PHONE_STATE" -> "Access phone state and identity"
            "android.permission.CALL_PHONE" -> "Make phone calls"
            "android.permission.READ_EXTERNAL_STORAGE" -> "Read external storage"
            "android.permission.WRITE_EXTERNAL_STORAGE" -> "Write to external storage"
            "android.permission.INTERNET" -> "Access internet"
            "android.permission.ACCESS_NETWORK_STATE" -> "View network connections"
            "android.permission.ACCESS_WIFI_STATE" -> "View Wi-Fi connections"
            else -> "System permission: ${permission.substringAfterLast('.')}"
        }
    }
}
