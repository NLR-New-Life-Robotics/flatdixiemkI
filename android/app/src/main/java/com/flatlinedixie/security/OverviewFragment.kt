package com.flatlinedixie.security

import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import androidx.fragment.app.Fragment
import androidx.lifecycle.ViewModelProvider
import com.google.android.material.button.MaterialButton
import com.google.android.material.card.MaterialCardView

class OverviewFragment : Fragment() {
    private lateinit var viewModel: SecurityViewModel

    override fun onCreateView(
        inflater: LayoutInflater,
        container: ViewGroup?,
        savedInstanceState: Bundle?
    ): View? {
        return inflater.inflate(R.layout.fragment_overview, container, false)
    }

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        super.onViewCreated(view, savedInstanceState)
        viewModel = ViewModelProvider(requireActivity())[SecurityViewModel::class.java]

        val scanButton = view.findViewById<MaterialButton>(R.id.btnScan)
        val statusCard = view.findViewById<MaterialCardView>(R.id.statusCard)
        val statusText = view.findViewById<TextView>(R.id.statusText)
        val lastScanText = view.findViewById<TextView>(R.id.lastScanText)

        scanButton.setOnClickListener {
            performSecurityScan()
        }

        viewModel.securityStatus.observe(viewLifecycleOwner) { status ->
            statusText.text = status
        }

        viewModel.lastScanTime.observe(viewLifecycleOwner) { time ->
            lastScanText.text = if (time.isNullOrEmpty()) {
                getString(R.string.no_scan_yet)
            } else {
                getString(R.string.last_scan, time)
            }
        }
    }

    private fun performSecurityScan() {
        viewModel.performSecurityScan(requireContext())
    }
}