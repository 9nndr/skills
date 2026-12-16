package dev.example.catalog;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;

class Footer {
    static View create(ViewGroup parent) {
        return LayoutInflater.from(parent.getContext()).inflate(R.layout.footer, parent, false);
    }
}
