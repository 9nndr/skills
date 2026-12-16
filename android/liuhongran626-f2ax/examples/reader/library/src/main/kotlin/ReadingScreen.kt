package dev.example.reader

import android.content.Context
import android.util.AttributeSet
import android.view.LayoutInflater
import android.view.ViewGroup

class ShelfButton(context: Context, attrs: AttributeSet) : android.widget.Button(context, attrs)

fun createBar(parent: ViewGroup) =
    LayoutInflater.from(parent.context).inflate(R.layout.reading_bar, parent, false)
