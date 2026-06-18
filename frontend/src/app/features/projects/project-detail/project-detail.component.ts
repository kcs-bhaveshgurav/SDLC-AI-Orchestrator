import { Component, inject, OnInit } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTabsModule } from '@angular/material/tabs';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { ProjectService } from '../../../core/services/project.service';
import { Project, TraceabilityLink } from '../../../models';

@Component({
  selector: 'app-project-detail',
  standalone: true,
  imports: [
    RouterLink, MatCardModule, MatButtonModule, MatIconModule,
    MatTabsModule, MatProgressBarModule, MatSnackBarModule,
  ],
  template: `
    @if (project) {
      <div class="header">
        <div>
          <h1>{{ project.name }}</h1>
          <p>{{ project.description }}</p>
        </div>
        <div class="actions">
          <a mat-stroked-button [routerLink]="['/projects', project.id, 'requirements']">
            <mat-icon>upload_file</mat-icon> Requirements
          </a>
        </div>
      </div>

      <mat-card class="workflow-card">
        <mat-card-header><mat-card-title>SDLC Workflow Pipeline</mat-card-title></mat-card-header>
        <mat-card-content>
          <div class="pipeline">
            @for (step of workflowSteps; track step.key) {
              <div class="step">
                <mat-icon>{{ step.icon }}</mat-icon>
                <span>{{ step.label }}</span>
                <button mat-stroked-button (click)="generate(step.key)" [disabled]="generating">
                  Generate
                </button>
                <a mat-button [routerLink]="['/projects', projectId, step.route]">View</a>
              </div>
            }
          </div>
          @if (generating) { <mat-progress-bar mode="indeterminate" /> }
        </mat-card-content>
      </mat-card>

      <mat-card>
        <mat-card-header><mat-card-title>Traceability</mat-card-title></mat-card-header>
        <mat-card-content>
          @if (traceLinks.length) {
            <table class="trace-table">
              <thead><tr><th>Source</th><th></th><th>Target</th></tr></thead>
              <tbody>
                @for (link of traceLinks; track link.id) {
                  <tr>
                    <td>{{ link.source_type }}: {{ link.source_id }}</td>
                    <td>→</td>
                    <td>{{ link.target_type }}: {{ link.target_id }}</td>
                  </tr>
                }
              </tbody>
            </table>
          } @else {
            <p>No traceability links yet. Generate artifacts to build the chain.</p>
          }
        </mat-card-content>
      </mat-card>
    }
  `,
  styles: [`
    .header { display: flex; justify-content: space-between; margin-bottom: 24px; }
    .pipeline { display: flex; flex-direction: column; gap: 12px; }
    .step { display: flex; align-items: center; gap: 12px; padding: 8px; border-radius: 8px; background: rgba(0,0,0,0.03); }
    .trace-table { width: 100%; border-collapse: collapse; }
    .trace-table th, .trace-table td { padding: 8px; text-align: left; border-bottom: 1px solid rgba(0,0,0,0.1); }
    .workflow-card { margin-bottom: 24px; }
  `],
})
export class ProjectDetailComponent implements OnInit {
  private route = inject(ActivatedRoute);
  private projectService = inject(ProjectService);
  private snackBar = inject(MatSnackBar);

  project: Project | null = null;
  traceLinks: TraceabilityLink[] = [];
  generating = false;
  projectId = '';

  workflowSteps = [
    { key: 'brd', label: 'BRD', icon: 'description', route: 'brd' },
    { key: 'prd', label: 'PRD', icon: 'assignment', route: 'prd' },
    { key: 'userstories', label: 'User Stories', icon: 'list_alt', route: 'stories' },
    { key: 'devprompt', label: 'Dev Prompts', icon: 'code', route: 'dev-prompts' },
    { key: 'testcases', label: 'QA Test Cases', icon: 'bug_report', route: 'qa' },
  ];

  ngOnInit(): void {
    this.projectId = this.route.snapshot.paramMap.get('id')!;
    this.projectService.getProject(this.projectId).subscribe((p) => (this.project = p));
    this.projectService.getTraceability(this.projectId).subscribe((res) => (this.traceLinks = res.links));
  }

  generate(type: string): void {
    this.generating = true;
    this.projectService.generate(this.projectId, type).subscribe({
      next: (res) => {
        this.generating = false;
        this.snackBar.open(`${type.toUpperCase()} generation ${res.status}`, 'Close', { duration: 3000 });
        this.projectService.getTraceability(this.projectId).subscribe((r) => (this.traceLinks = r.links));
      },
      error: (err) => {
        this.generating = false;
        this.snackBar.open(err.error?.detail || 'Generation failed', 'Close', { duration: 5000 });
      },
    });
  }
}
