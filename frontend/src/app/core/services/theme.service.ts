import { Injectable, signal } from '@angular/core';

@Injectable({ providedIn: 'root' })
export class ThemeService {
  isDark = signal(this.loadTheme());

  toggleTheme(): void {
    this.isDark.update((v) => !v);
    this.applyTheme();
  }

  setDarkMode(dark: boolean): void {
    this.isDark.set(dark);
    this.applyTheme();
  }

  private loadTheme(): boolean {
    const saved = localStorage.getItem('theme');
    if (saved) return saved === 'dark';
    return window.matchMedia('(prefers-color-scheme: dark)').matches;
  }

  private applyTheme(): void {
    const dark = this.isDark();
    localStorage.setItem('theme', dark ? 'dark' : 'light');
    document.body.classList.toggle('dark-theme', dark);
    document.body.classList.toggle('light-theme', !dark);
  }

  initTheme(): void {
    this.applyTheme();
  }
}
