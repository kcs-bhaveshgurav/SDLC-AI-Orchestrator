import { Component, inject, OnInit } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTabsModule } from '@angular/material/tabs';
import { MatChipsModule } from '@angular/material/chips';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { ProjectService } from '../../../core/services/project.service';
import { TestCase } from '../../../models';

@Component({
  selector: 'app-qa-viewer',
  standalone: true,
  imports: [RouterLink, MatCardModule, MatButtonModule, MatIconModule, MatTabsModule, MatChipsModule, MatProgressSpinnerModule],
  template: `
    <a mat-button [routerLink]="['/projects', projectId]"><mat-icon>arrow_back</mat-icon> Back</a>
    <h1>QA Test Cases</h1>
    @if (loading) { <mat-spinner /> }
    @else if (testCases.length) {
      <mat-tab-group>
        @for (cat of categories; track cat) {
          <mat-tab [label]="cat + ' (' + getByCategory(cat).length + ')'">
            <div class="card-grid">
              @for (tc of getByCategory(cat); track tc.id) {
                <mat-card>
                  <mat-card-header>
                    <mat-card-title>{{ tc.test_id }}: {{ tc.title }}</mat-card-title>
                    <mat-card-subtitle>{{ tc.subcategory || tc.category }}</mat-card-subtitle>
                  </mat-card-header>
                  <mat-card-content>
                    <p>{{ tc.description }}</p>
                    @if (tc.preconditions) { <p><strong>Preconditions:</strong> {{ tc.preconditions }}</p> }
                    <h4>Steps</h4>
                    <pre>{{ tc.steps }}</pre>
                    <p><strong>Expected:</strong> {{ tc.expected_result }}</p>
                    <mat-chip-set>
                      @if (tc.priority) { <mat-chip>{{ tc.priority }}</mat-chip> }
                      @if (tc.related_story_id) { <mat-chip>{{ tc.related_story_id }}</mat-chip> }
                    </mat-chip-set>
                  </mat-card-content>
                </mat-card>
              }
            </div>
          </mat-tab>
        }
      </mat-tab-group>
    } @else {
      <mat-card><mat-card-content><p>No test cases generated yet.</p></mat-card-content></mat-card>
    }
  `,
})
export class QaViewerComponent implements OnInit {
  private route = inject(ActivatedRoute);
  private projectService = inject(ProjectService);

  projectId = '';
  testCases: TestCase[] = [];
  categories = ['functional', 'security', 'performance', 'edge_case'];
  loading = true;

  ngOnInit(): void {
    this.projectId = this.route.snapshot.paramMap.get('id')!;
    this.projectService.getTestCases(this.projectId).subscribe({
      next: (tc) => { this.testCases = tc; this.loading = false; },
      error: () => { this.loading = false; },
    });
  }

  getByCategory(cat: string): TestCase[] {
    return this.testCases.filter((tc) => tc.category === cat);
  }
}
