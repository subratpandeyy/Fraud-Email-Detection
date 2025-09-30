// API service for email fraud detection backend
const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000"

export interface EmailAnalysisRequest {
  subject: string
  sender: string
  content: string
  headers?: Record<string, string>
}

export interface EmailAnalysisResponse {
  id: string
  subject: string
  sender: string
  timestamp: string
  threat_score: number
  status: "safe" | "suspicious" | "threat" | "scanning"
  flags: string[]
  confidence: number
  analysis_details: {
    processing_time_ms: number
    model_version: string
    features_analyzed: Record<string, any>
    fraud_probability?: number
  }
}

export interface BatchAnalysisRequest {
  emails: EmailAnalysisRequest[]
}

export interface BatchAnalysisResponse {
  results: EmailAnalysisResponse[]
  summary: {
    total_emails: number
    threat_distribution: Record<string, number>
    average_threat_score: number
    high_risk_count: number
    processing_time: string
  }
}

export interface HealthResponse {
  status: string
  timestamp: string
  model_loaded: boolean
  api_version: string
  uptime: string
}

export interface ModelStatusResponse {
  model_loaded: boolean
  model_version: string
  last_trained: string | null
  accuracy: number | null
}

class ApiService {
  private baseUrl: string

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl
  }

  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`

    const config: RequestInit = {
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
      ...options,
    }

    try {
      const response = await fetch(url, config)

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`)
      }

      return await response.json()
    } catch (error) {
      console.error(`API request failed: ${url}`, error)
      throw error
    }
  }

  // Health and status endpoints
  async getHealth(): Promise<HealthResponse> {
    return this.request<HealthResponse>("/health")
  }

  async getModelStatus(): Promise<ModelStatusResponse> {
    return this.request<ModelStatusResponse>("/api/model/status")
  }

  // Email analysis endpoints
  async analyzeEmail(email: EmailAnalysisRequest): Promise<EmailAnalysisResponse> {
    return this.request<EmailAnalysisResponse>("/api/analyze", {
      method: "POST",
      body: JSON.stringify(email),
    })
  }

  async batchAnalyzeEmails(request: BatchAnalysisRequest): Promise<BatchAnalysisResponse> {
    return this.request<BatchAnalysisResponse>("/api/analyze/batch", {
      method: "POST",
      body: JSON.stringify(request),
    })
  }

  // Training endpoints
  async trainModel(datasetPath?: string, retrain = false): Promise<any> {
    return this.request("/api/train", {
      method: "POST",
      body: JSON.stringify({ dataset_path: datasetPath, retrain }),
    })
  }

  // Feedback endpoint
  async submitFeedback(emailId: string, isCorrect: boolean, feedback = ""): Promise<any> {
    return this.request("/api/v1/analyze/feedback", {
      method: "POST",
      body: JSON.stringify({
        email_id: emailId,
        is_correct: isCorrect,
        user_feedback: feedback,
      }),
    })
  }

  // Get API statistics
  async getStats(): Promise<any> {
    return this.request("/api/stats")
  }
}

export const apiService = new ApiService()
export default apiService
