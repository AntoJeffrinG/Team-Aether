export interface Course {
  id: number;
  title: string;
  description: string;
  domain: string;
  // Add more fields as needed
}

export interface RecommendResponse {
  courses: Course[];
}

export async function getRecommendedCourses(skill_name: string, skill_rank: string): Promise<RecommendResponse> {
  const params = new URLSearchParams({ skill_name, skill_rank });
  const resp = await fetch(`${import.meta.env.VITE_BACKEND_URL || ''}/recommend_courses?${params.toString()}`);
  if (!resp.ok) {
    throw new Error('Failed to fetch recommended courses');
  }
  return resp.json();
}
