import { Component, inject } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { MatToolbarModule } from '@angular/material/toolbar';
import { MatSidenavModule } from '@angular/material/sidenav';
import { MatListModule } from '@angular/material/list';
import { MatIconModule } from '@angular/material/icon';
import { MatButtonModule } from '@angular/material/button';
import { AuthService } from '../../core/services/auth.service';
import { ThemeService } from '../../core/services/theme.service';

@Component({
  selector: 'app-main-layout',
  standalone: true,
  imports: [RouterOutlet, RouterLink, RouterLinkActive, MatToolbarModule, MatSidenavModule, MatListModule, MatIconModule, MatButtonModule],
  template: `
    <mat-sidenav-container class="layout-container">
      <mat-sidenav mode="side" opened class="sidenav">
        <div class="brand">
          <mat-icon>hub</mat-icon>
          <span>SDLC AI</span>
        </div>
        <mat-nav-list>
          @for (item of navItems; track item.path) {
            <a mat-list-item [routerLink]="item.path" routerLinkActive="active">
              <mat-icon matListItemIcon>{{ item.icon }}</mat-icon>
              <span matListItemTitle>{{ item.label }}</span>
            </a>
          }
        </mat-nav-list>
      </mat-sidenav>
      <mat-sidenav-content>
        <mat-toolbar color="primary">
          <span>SDLC AI Orchestrator</span>
          <span class="spacer"></span>
          <button mat-icon-button (click)="theme.toggleTheme()" [attr.aria-label]="theme.isDark() ? 'Light mode' : 'Dark mode'">
            <mat-icon>{{ theme.isDark() ? 'light_mode' : 'dark_mode' }}</mat-icon>
          </button>
          <button mat-button (click)="logout()">
            <mat-icon>logout</mat-icon> Logout
          </button>
        </mat-toolbar>
        <main class="page-container">
          <router-outlet />
        </main>
      </mat-sidenav-content>
    </mat-sidenav-container>
  `,
  styles: [`
    .layout-container { height: 100vh; }
    .sidenav { width: 260px; }
    .brand {
      display: flex; align-items: center; gap: 8px;
      padding: 20px 16px; font-size: 1.2rem; font-weight: 500;
    }
    .active { background: rgba(0,0,0,0.08); }
    .spacer { flex: 1; }
  `],
})
export class MainLayoutComponent {
  auth = inject(AuthService);
  theme = inject(ThemeService);

  navItems = [
    { path: '/dashboard', icon: 'dashboard', label: 'Dashboard' },
    { path: '/projects', icon: 'folder', label: 'Projects' },
    { path: '/settings', icon: 'settings', label: 'Settings' },
  ];

  logout(): void {
    this.auth.logout();
    window.location.href = '/login';
  }
}
