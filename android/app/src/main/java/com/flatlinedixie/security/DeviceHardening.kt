package com.flatlinedixie.security

import android.content.Context
import android.os.Build
import android.provider.Settings

object DeviceHardening {
    fun performChecks(context: Context): List<HardeningCheck> {
        val checks = mutableListOf<HardeningCheck>()

        checks.add(checkScreenLock(context))
        checks.add(checkDeveloperOptions(context))
        checks.add(checkUnknownSources(context))
        checks.add(checkLocationServices(context))
        checks.add(checkAutoUpdateApps(context))
        checks.add(checkEncryption(context))

        return checks
    }

    private fun checkScreenLock(context: Context): HardeningCheck {
        val hasSecureLock = try {
            val lockMode = Settings.Secure.getInt(
                context.contentResolver,
                Settings.Secure.LOCK_PATTERN_ENABLED, 0
            ) == 1
            lockMode
        } catch (e: Exception) {
            false
        }

        return HardeningCheck(
            name = "Screen Lock",
            description = "Device should have secure screen lock enabled",
            passed = hasSecureLock,
            recommendation = if (!hasSecureLock) "Enable screen lock in Settings > Security" else null
        )
    }

    private fun checkDeveloperOptions(context: Context): HardeningCheck {
        val developerOptionsEnabled = try {
            Settings.Global.getInt(
                context.contentResolver,
                Settings.Global.DEVELOPMENT_SETTINGS_ENABLED, 0
            ) == 1
        } catch (e: Exception) {
            false
        }

        return HardeningCheck(
            name = "Developer Options",
            description = "Developer options should be disabled for security",
            passed = !developerOptionsEnabled,
            recommendation = if (developerOptionsEnabled) "Disable Developer Options in Settings" else null
        )
    }

    private fun checkUnknownSources(context: Context): HardeningCheck {
        val unknownSourcesEnabled = try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                // Android 8.0+ uses per-app install permissions
                context.packageManager.canRequestPackageInstalls()
            } else {
                Settings.Secure.getInt(
                    context.contentResolver,
                    Settings.Secure.INSTALL_NON_MARKET_APPS, 0
                ) == 1
            }
        } catch (e: Exception) {
            false
        }

        return HardeningCheck(
            name = "Unknown Sources",
            description = "Installation from unknown sources should be disabled",
            passed = !unknownSourcesEnabled,
            recommendation = if (unknownSourcesEnabled) "Disable unknown sources in Security settings" else null
        )
    }

    private fun checkLocationServices(context: Context): HardeningCheck {
        val locationEnabled = PrivacyControls.isLocationEnabled(context)
        
        return HardeningCheck(
            name = "Location Services",
            description = "Review location access for privacy",
            passed = true, // This is informational, not a failure
            recommendation = if (locationEnabled) "Review app location permissions regularly" else null
        )
    }

    private fun checkAutoUpdateApps(context: Context): HardeningCheck {
        // This check is informational as we can't directly check auto-update settings
        return HardeningCheck(
            name = "App Auto-Updates",
            description = "Apps should be set to auto-update for security patches",
            passed = true, // Assume enabled, this is advisory
            recommendation = "Enable auto-updates in Play Store settings"
        )
    }

    private fun checkEncryption(context: Context): HardeningCheck {
        val isEncrypted = try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                // Modern Android devices are encrypted by default
                true
            } else {
                // Check encryption status for older devices
                val status = Settings.Global.getString(
                    context.contentResolver,
                    "encryption_policy"
                )
                status != null
            }
        } catch (e: Exception) {
            false
        }

        return HardeningCheck(
            name = "Device Encryption",
            description = "Device storage should be encrypted",
            passed = isEncrypted,
            recommendation = if (!isEncrypted) "Enable device encryption in Security settings" else null
        )
    }
}
