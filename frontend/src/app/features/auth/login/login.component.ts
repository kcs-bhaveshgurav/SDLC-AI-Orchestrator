import { Component, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';
import { MatTabsModule } from '@angular/material/tabs';
import { AuthService } from '../../../core/services/auth.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [ReactiveFormsModule, MatCardModule, MatFormFieldModule, MatInputModule, MatButtonModule, MatTabsModule],
  template: `
    <div class="login-container">
      <mat-card class="login-card">
        <mat-card-header>
          <mat-card-title>SDLC AI Orchestrator</mat-card-title>
          <mat-card-subtitle>Transform requirements into delivery artifacts</mat-card-subtitle>
        </mat-card-header>
        <mat-card-content>
          <mat-tab-group>
            <mat-tab label="Login">
              <form [formGroup]="loginForm" (ngSubmit)="onLogin()" class="form">
                <mat-form-field appearance="outline" class="full-width">
                  <mat-label>Email</mat-label>
                  <input matInput formControlName="email" type="email" />
                </mat-form-field>
                <mat-form-field appearance="outline" class="full-width">
                  <mat-label>Password</mat-label>
                  <input matInput formControlName="password" type="password" />
                </mat-form-field>
                @if (error) { <p class="error">{{ error }}</p> }
                <button mat-flat-button color="primary" type="submit" [disabled]="loginForm.invalid || loading" class="full-width">
                  {{ loading ? 'Signing in...' : 'Sign In' }}
                </button>
              </form>
            </mat-tab>
            <mat-tab label="Register">
              <form [formGroup]="registerForm" (ngSubmit)="onRegister()" class="form">
                <mat-form-field appearance="outline" class="full-width">
                  <mat-label>Full Name</mat-label>
                  <input matInput formControlName="fullName" />
                </mat-form-field>
                <mat-form-field appearance="outline" class="full-width">
                  <mat-label>Email</mat-label>
                  <input matInput formControlName="email" type="email" />
                </mat-form-field>
                <mat-form-field appearance="outline" class="full-width">
                  <mat-label>Password</mat-label>
                  <input matInput formControlName="password" type="password" />
                </mat-form-field>
                <button mat-flat-button color="primary" type="submit" [disabled]="registerForm.invalid || loading" class="full-width">
                  Create Account
                </button>
              </form>
            </mat-tab>
          </mat-tab-group>
        </mat-card-content>
      </mat-card>
    </div>
  `,
  styles: [`
    .login-container {
      display: flex; justify-content: center; align-items: center;
      min-height: 100vh; padding: 24px;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .login-card { width: 100%; max-width: 420px; padding: 16px; }
    .form { display: flex; flex-direction: column; gap: 8px; padding-top: 16px; }
    .error { color: #f44336; font-size: 14px; }
  `],
})
export class LoginComponent {
  private fb = inject(FormBuilder);
  private auth = inject(AuthService);
  private router = inject(Router);

  loading = false;
  error = '';

  loginForm = this.fb.group({
    email: ['', [Validators.required, Validators.email]],
    password: ['', [Validators.required, Validators.minLength(8)]],
  });

  registerForm = this.fb.group({
    fullName: ['', Validators.required],
    email: ['', [Validators.required, Validators.email]],
    password: ['', [Validators.required, Validators.minLength(8)]],
  });

  onLogin(): void {
    if (this.loginForm.invalid) return;
    this.loading = true;
    this.error = '';
    const { email, password } = this.loginForm.value;
    this.auth.login(email!, password!).subscribe({
      next: () => this.router.navigate(['/dashboard']),
      error: (err) => { this.error = err.error?.detail || 'Login failed'; this.loading = false; },
      complete: () => { this.loading = false; },
    });
  }

  onRegister(): void {
    if (this.registerForm.invalid) return;
    this.loading = true;
    const { fullName, email, password } = this.registerForm.value;
    this.auth.register(email!, fullName!, password!).subscribe({
      next: () => this.onLogin(),
      error: (err) => { this.error = err.error?.detail || 'Registration failed'; this.loading = false; },
    });
  }
}
