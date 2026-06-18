import { Component, inject, OnInit } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatChipsModule } from '@angular/material/chips';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { ProjectService } from '../../../core/services/project.service';
import { UserStory } from '../../../models';

@Component({
  selector: 'app-story-viewer',
  standalone: true,
  imports: [RouterLink, MatCardModule, MatButtonModule, MatIconModule, MatChipsModule, MatProgressSpinnerModule],
  template: `
    <a mat-button [routerLink]="['/projects', projectId]"><mat-icon>arrow_back</mat-icon> Back</a>
    <h1>User Stories</h1>
    @if (loading) { <mat-spinner /> }
    @else if (stories.length) {
      <div class="card-grid">
        @for (story of stories; track story.id) {
          <mat-card>
            <mat-card-header>
              <mat-card-title>{{ story.story_id }}: {{ story.title }}</mat-card-title>
              <mat-card-subtitle>Epic: {{ story.epic }}</mat-card-subtitle>
            </mat-card-header>
            <mat-card-content>
              <p><strong>As a</strong> {{ story.as_a }}</p>
              <p><strong>I want</strong> {{ story.i_want }}</p>
              <p><strong>So that</strong> {{ story.so_that }}</p>
              <h4>Acceptance Criteria</h4>
              <pre>{{ story.acceptance_criteria }}</pre>
              <mat-chip-set>
                @if (story.story_points) { <mat-chip>{{ story.story_points }} pts</mat-chip> }
                @if (story.priority) { <mat-chip>{{ story.priority }}</mat-chip> }
              </mat-chip-set>
            </mat-card-content>
          </mat-card>
        }
      </div>
    } @else {
      <mat-card><mat-card-content><p>No user stories generated yet.</p></mat-card-content></mat-card>
    }
  `,
})
export class StoryViewerComponent implements OnInit {
  private route = inject(ActivatedRoute);
  private projectService = inject(ProjectService);

  projectId = '';
  stories: UserStory[] = [];
  loading = true;

  ngOnInit(): void {
    this.projectId = this.route.snapshot.paramMap.get('id')!;
    this.projectService.getUserStories(this.projectId).subscribe({
      next: (s) => { this.stories = s; this.loading = false; },
      error: () => { this.loading = false; },
    });
  }
}
