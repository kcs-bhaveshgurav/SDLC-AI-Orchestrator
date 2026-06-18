import { AsyncPipe } from '@angular/common';
import { Component, inject, OnInit } from '@angular/core';
import { RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { AuthService } from '../../core/services/auth.service';
import { ProjectService } from '../../core/services/project.service';
import { Project } from '../../models';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [AsyncPipe, RouterLink, MatCardModule, MatButtonModule, MatIconModule, MatProgressSpinnerModule],
  template: `
    <h1>Dashboard</h1>
    @if (user$ | async; as user) {
      <p>Welcome, {{ user.full_name }} ({{ user.role }})</p>
    }
    <div class="card-grid">
      <mat-card>
        <mat-card-header><mat-card-title>Projects</mat-card-title></mat-card-header>
        <mat-card-content><h2>{{ totalProjects }}</h2></mat-card-content>
        <mat-card-actions><a mat-button routerLink="/projects">View All</a></mat-card-actions>
      </mat-card>
      <mat-card>
        <mat-card-header><mat-card-title>Workflow Pipeline</mat-card-title></mat-card-header>
        <mat-card-content>
          <p>Requirement → BRD → PRD → Stories → Dev Prompts → QA</p>
        </mat-card-content>
      </mat-card>
      <mat-card>
        <mat-card-header><mat-card-title>Quick Start</mat-card-title></mat-card-header>
        <mat-card-content><p>Create a project and upload requirements to begin.</p></mat-card-content>
        <mat-card-actions><a mat-flat-button color="primary" routerLink="/projects">New Project</a></mat-card-actions>
      </mat-card>
    </div>
    @if (loading) { <mat-spinner diameter="40" /> }
    @if (recentProjects.length) {
      <h2>Recent Projects</h2>
      <div class="card-grid">
        @for (project of recentProjects; track project.id) {
          <mat-card>
            <mat-card-header><mat-card-title>{{ project.name }}</mat-card-title></mat-card-header>
            <mat-card-content><p>{{ project.description || 'No description' }}</p></mat-card-content>
            <mat-card-actions><a mat-button [routerLink]="['/projects', project.id]">Open</a></mat-card-actions>
          </mat-card>
        }
      </div>
    }
  `,
})
export class DashboardComponent implements OnInit {
  private projectService = inject(ProjectService);
  auth = inject(AuthService);

  user$ = this.auth.currentUser$;
  recentProjects: Project[] = [];
  totalProjects = 0;
  loading = true;

  ngOnInit(): void {
    if (this.auth.isAuthenticated()) {
      this.auth.loadCurrentUser().subscribe();
    }
    this.projectService.getProjects().subscribe({
      next: (res) => {
        this.recentProjects = res.items.slice(0, 3);
        this.totalProjects = res.total;
        this.loading = false;
      },
      error: () => { this.loading = false; },
    });
  }
}
