import { DatePipe } from '@angular/common';
import { Component, inject, OnInit } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { FormBuilder, FormsModule, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatTabsModule } from '@angular/material/tabs';
import { MatSelectModule } from '@angular/material/select';
import { MatListModule } from '@angular/material/list';
import { MatIconModule } from '@angular/material/icon';
import { ProjectService } from '../../../core/services/project.service';
import { Requirement } from '../../../models';

@Component({
  selector: 'app-requirement-upload',
  standalone: true,
  imports: [
    RouterLink, FormsModule, ReactiveFormsModule, MatCardModule, MatButtonModule,
    MatFormFieldModule, MatInputModule, MatTabsModule, MatSelectModule, MatListModule, MatIconModule, DatePipe,
  ],
  template: `
    <a mat-button routerLink="../"><mat-icon>arrow_back</mat-icon> Back to Project</a>
    <h1>Requirement Intake</h1>

    <mat-tab-group>
      <mat-tab label="Text Input">
        <mat-card>
          <mat-card-content>
            <form [formGroup]="textForm" (ngSubmit)="submitText()">
              <mat-form-field appearance="outline" class="full-width">
                <mat-label>Title</mat-label>
                <input matInput formControlName="title" />
              </mat-form-field>
              <mat-form-field appearance="outline" class="full-width">
                <mat-label>Source Type</mat-label>
                <mat-select formControlName="source_type">
                  <mat-option value="text">Text</mat-option>
                  <mat-option value="markdown">Markdown</mat-option>
                  <mat-option value="meeting_notes">Meeting Notes</mat-option>
                </mat-select>
              </mat-form-field>
              <mat-form-field appearance="outline" class="full-width">
                <mat-label>Requirements</mat-label>
                <textarea matInput formControlName="content" rows="12"></textarea>
              </mat-form-field>
              <button mat-flat-button color="primary" type="submit" [disabled]="textForm.invalid">Save Requirement</button>
            </form>
          </mat-card-content>
        </mat-card>
      </mat-tab>
      <mat-tab label="File Upload">
        <mat-card>
          <mat-card-content>
            <mat-form-field appearance="outline" class="full-width">
              <mat-label>Title</mat-label>
              <input matInput [(ngModel)]="uploadTitle" [ngModelOptions]="{standalone: true}" />
            </mat-form-field>
            <input type="file" (change)="onFileSelected($event)" accept=".txt,.md,.pdf,.docx" />
            <br /><br />
            <button mat-flat-button color="primary" (click)="uploadFile()" [disabled]="!selectedFile || !uploadTitle">
              Upload Document
            </button>
          </mat-card-content>
        </mat-card>
      </mat-tab>
    </mat-tab-group>

    <h2>Version History</h2>
    <mat-list>
      @for (req of requirements; track req.id) {
        <mat-list-item>
          <mat-icon matListItemIcon>history</mat-icon>
          <span matListItemTitle>v{{ req.version }}: {{ req.title }}</span>
          <span matListItemLine>{{ req.source_type }} · {{ req.created_at | date:'medium' }}</span>
          @if (req.is_current) { <mat-icon matListItemMeta color="primary">check_circle</mat-icon> }
        </mat-list-item>
      }
    </mat-list>
  `,
})
export class RequirementUploadComponent implements OnInit {
  private route = inject(ActivatedRoute);
  private fb = inject(FormBuilder);
  private projectService = inject(ProjectService);

  projectId = '';
  requirements: Requirement[] = [];
  uploadTitle = '';
  selectedFile: File | null = null;

  textForm = this.fb.group({
    title: ['', Validators.required],
    content: ['', Validators.required],
    source_type: ['text'],
  });

  ngOnInit(): void {
    this.projectId = this.route.snapshot.paramMap.get('id')!;
    this.loadRequirements();
  }

  loadRequirements(): void {
    this.projectService.getRequirements(this.projectId).subscribe((r) => (this.requirements = r));
  }

  submitText(): void {
    if (this.textForm.invalid) return;
    this.projectService.createRequirement(this.projectId, this.textForm.value as any).subscribe(() => {
      this.textForm.reset({ source_type: 'text' });
      this.loadRequirements();
    });
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    this.selectedFile = input.files?.[0] || null;
  }

  uploadFile(): void {
    if (!this.selectedFile || !this.uploadTitle) return;
    this.projectService.uploadRequirement(this.projectId, this.uploadTitle, this.selectedFile).subscribe(() => {
      this.uploadTitle = '';
      this.selectedFile = null;
      this.loadRequirements();
    });
  }
}
