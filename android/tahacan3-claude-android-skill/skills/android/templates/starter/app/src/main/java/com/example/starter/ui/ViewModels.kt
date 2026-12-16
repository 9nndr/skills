package com.example.starter.ui

import androidx.lifecycle.ViewModelProvider.AndroidViewModelFactory.Companion.APPLICATION_KEY
import androidx.lifecycle.viewmodel.CreationExtras
import com.example.starter.AppContainer
import com.example.starter.container

/** Inside a `viewModelFactory { initializer { ... } }`: the app's container, to pass what the ViewModel needs. */
fun CreationExtras.container(): AppContainer = checkNotNull(this[APPLICATION_KEY]).container
