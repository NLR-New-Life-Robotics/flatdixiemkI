package com.flatlinedixie.security

import android.content.Context
import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.launch
import java.text.SimpleDateFormat
import java.util.*

class SecurityViewModel : ViewModel() {
    private val _securityStatus = MutableLiveData<String>()
    val securityStatus: LiveData<String> = _securityStatus

    private val _lastScanTime = MutableLiveData<String>()
    val lastScanTime: LiveData<String> = _lastScanTime

    private val _permissionList = MutableLiveData<List<PermissionInfo>>()
    val permissionList: LiveData<List<PermissionInfo>> = _permissionList

    private val _networkStatus = MutableLiveData<NetworkStatus>()
    val networkStatus: LiveData<NetworkStatus> = _networkStatus

    private val _appList = MutableLiveData<List<AppInfo>>()
    val appList: LiveData<List<AppInfo>> = _appList

    private val _hardeningChecks = MutableLiveData<List<HardeningCheck>>()
    val hardeningChecks: LiveData<List<HardeningCheck>> = _hardeningChecks

    init {
        _securityStatus.value = "Ready to scan"
    }

    fun performSecurityScan(context: Context) {
        viewModelScope.launch {
            _securityStatus.value = "Scanning..."
            
            // Perform all security checks
            val permissions = PermissionAudit.getPermissionAnalysis(context)
            val network = NetworkMonitor.getNetworkStatus(context)
            val apps = AppAudit.getInstalledApps(context)
            val hardening = DeviceHardening.performChecks(context)

            _permissionList.value = permissions
            _networkStatus.value = network
            _appList.value = apps
            _hardeningChecks.value = hardening

            // Calculate overall status
            val criticalIssues = permissions.count { it.isDangerous } +
                    (if (network.hasSecurityIssues) 1 else 0) +
                    apps.count { it.hasSuspiciousPermissions } +
                    hardening.count { !it.passed }

            _securityStatus.value = when {
                criticalIssues == 0 -> "Secure - No issues found"
                criticalIssues <= 3 -> "Warning - $criticalIssues issues found"
                else -> "Critical - $criticalIssues security issues"
            }

            _lastScanTime.value = SimpleDateFormat("MMM dd, yyyy HH:mm", Locale.getDefault())
                .format(Date())
        }
    }
}

data class PermissionInfo(
    val name: String,
    val isGranted: Boolean,
    val isDangerous: Boolean,
    val description: String
)

data class NetworkStatus(
    val type: String,
    val isSecure: Boolean,
    val hasVpn: Boolean,
    val hasSecurityIssues: Boolean,
    val recommendations: List<String>
)

data class AppInfo(
    val name: String,
    val packageName: String,
    val permissions: List<String>,
    val hasSuspiciousPermissions: Boolean,
    val riskLevel: String
)

data class HardeningCheck(
    val name: String,
    val description: String,
    val passed: Boolean,
    val recommendation: String?
)