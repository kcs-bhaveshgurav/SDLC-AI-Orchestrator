import { Component, inject, OnInit } from '@angular/core';
import { RouterLink } from '@angular/router';
import { FormBuilder, FormsModule, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatIconModule } from '@angular/material/icon';
import { MatDialogModule } from '@angular/material/dialog';
import { MatChipsModule } from '@angular/material/chips';
import { ProjectService } from '../../../core/services/project.service';
import { Project } from '../../../models';

@Component({
  selector: 'app-project-list',
  standalone: true,
  imports: [
    RouterLink, FormsModule, ReactiveFormsModule, MatCardModule, MatButtonModule,
    MatFormFieldModule, MatInputModule, MatIconModule, MatDialogModule, MatChipsModule,
  ],
  template: `
    <div class="header">
      <h1>Projects</h1>
      <button mat-flat-button color="primary" (click)="showForm = !showForm">
        <mat-icon>add</mat-icon> New Project
      </button>
    </div>

    <mat-form-field appearance="outline" class="search-field">
      <mat-label>Search projects</mat-label>
      <input matInput [(ngModel)]="search" (keyup.enter)="loadProjects()" />
      <button mat-icon-button matSuffix (click)="loadProjects()"><mat-icon>search</mat-icon></button>
    </mat-form-field>

    @if (showForm) {
      <mat-card class="create-form">
        <mat-card-header><mat-card-title>Create Project</mat-card-title></mat-card-header>
        <mat-card-content>
          <form [formGroup]="form" (ngSubmit)="createProject()">
            <mat-form-field appearance="outline" class="full-width">
              <mat-label>Project Name</mat-label>
              <input matInput formControlName="name" />
            </mat-form-field>
            <mat-form-field appearance="outline" class="full-width">
              <mat-label>Description</mat-label>
              <textarea matInput formControlName="description" rows="3"></textarea>
            </mat-form-field>
            <mat-form-field appearance="outline" class="full-width">
              <mat-label>Industry</mat-label>
              <input matInput formControlName="industry" />
            </mat-form-field>
            <mat-form-field appearance="outline" class="full-width">
              <mat-label>Technology Stack</mat-label>
              <input matInput formControlName="technology_stack" />
            </mat-form-field>
            <button mat-flat-button color="primary" type="submit" [disabled]="form.invalid">Create</button>
          </form>
        </mat-card-content>
      </mat-card>
    }

    <div class="card-grid">
      @for (project of projects; track project.id) {
        <mat-card>
          <mat-card-header>
            <mat-card-title>{{ project.name }}</mat-card-title>
            <mat-card-subtitle>{{ project.industry || 'General' }}</mat-card-subtitle>
          </mat-card-header>
          <mat-card-content>
            <p>{{ project.description || 'No description' }}</p>
            <mat-chip-set>
              <mat-chip>{{ project.status }}</mat-chip>
            </mat-chip-set>
          </mat-card-content>
          <mat-card-actions>
            <a mat-button [routerLink]="['/projects', project.id]">View</a>
            @if (project.status === 'active') {
              <button mat-button (click)="archive(project.id)">Archive</button>
            }
          </mat-card-actions>
        </mat-card>
      }
    </div>
  `,
  styles: [`
    .header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
    .search-field { width: 100%; max-width: 400px; margin-bottom: 16px; }
    .create-form { margin-bottom: 24px; }
  `],
})
export class ProjectListComponent implements OnInit {
  private fb = inject(FormBuilder);
  private projectService = inject(ProjectService);

  projects: Project[] = [];
  search = '';
  showForm = false;

  form = this.fb.group({
    name: ['', Validators.required],
    description: [''],
    industry: [''],
    technology_stack: [''],
  });

  ngOnInit(): void { this.loadProjects(); }

  loadProjects(): void {
    this.projectService.getProjects(this.search || undefined).subscribe((res) => {
      this.projects = res.items;
    });
  }

  createProject(): void {
    if (this.form.invalid) return;
    this.projectService.createProject(this.form.value as Partial<Project>).subscribe(() => {
      this.showForm = false;
      this.form.reset();
      this.loadProjects();
    });
  }

  archive(id: string): void {
    this.projectService.archiveProject(id).subscribe(() => this.loadProjects());
  }
}
