import { AsyncPipe } from '@angular/common';
import { Component, inject } from '@angular/core';
import { MatCardModule } from '@angular/material/card';
import { MatSlideToggleModule } from '@angular/material/slide-toggle';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatSelectModule } from '@angular/material/select';
import { AuthService } from '../../core/services/auth.service';
import { ThemeService } from '../../core/services/theme.service';

@Component({
  selector: 'app-settings',
  standalone: true,
  imports: [AsyncPipe, MatCardModule, MatSlideToggleModule, MatFormFieldModule, MatSelectModule],
  template: `
    <h1>Settings</h1>
    <mat-card>
      <mat-card-header><mat-card-title>Appearance</mat-card-title></mat-card-header>
      <mat-card-content>
        <mat-slide-toggle [checked]="theme.isDark()" (change)="theme.setDarkMode($event.checked)">
          Dark Mode
        </mat-slide-toggle>
      </mat-card-content>
    </mat-card>
    <mat-card>
      <mat-card-header><mat-card-title>Account</mat-card-title></mat-card-header>
      <mat-card-content>
        @if (auth.currentUser$ | async; as user) {
          <p><strong>Name:</strong> {{ user.full_name }}</p>
          <p><strong>Email:</strong> {{ user.email }}</p>
          <p><strong>Role:</strong> {{ user.role }}</p>
        }
      </mat-card-content>
    </mat-card>
    <mat-card>
      <mat-card-header><mat-card-title>AI Provider</mat-card-title></mat-card-header>
      <mat-card-content>
        <p>Configure AI providers via backend environment variables (OpenAI, Anthropic, Gemini).</p>
      </mat-card-content>
    </mat-card>
  `,
  styles: [`mat-card { margin-bottom: 16px; }`],
})
export class SettingsComponent {
  auth = inject(AuthService);
  theme = inject(ThemeService);
}
