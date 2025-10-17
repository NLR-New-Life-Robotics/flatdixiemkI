package com.flatlinedixie.security

import android.content.Context
import android.provider.Settings

object PrivacyControls {
    fun isLocationEnabled(context: Context): Boolean {
        return Settings.Secure.getInt(
            context.contentResolver,
            Settings.Secure.LOCATION_MODE,
            Settings.Secure.LOCATION_MODE_OFF
        ) != Settings.Secure.LOCATION_MODE_OFF
    }
}
