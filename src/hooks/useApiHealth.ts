"use client"

import { useState, useEffect, useCallback } from "react"
import { apiService, type HealthResponse, type ModelStatusResponse } from "@/services/api"

export interface UseApiHealthReturn {
  health: HealthResponse | null
  modelStatus: ModelStatusResponse | null
  isLoading: boolean
  error: string | null
  refetch: () => Promise<void>
}

export function useApiHealth(): UseApiHealthReturn {
  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [modelStatus, setModelStatus] = useState<ModelStatusResponse | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchData = useCallback(async () => {
    setIsLoading(true)
    setError(null)

    try {
      const [healthData, modelData] = await Promise.all([apiService.getHealth(), apiService.getModelStatus()])

      setHealth(healthData)
      setModelStatus(modelData)
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : "Failed to fetch API status"
      setError(errorMessage)
      console.error("API health check failed:", err)
    } finally {
      setIsLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchData()

    // Set up periodic health checks every 30 seconds
    const interval = setInterval(fetchData, 30000)

    return () => clearInterval(interval)
  }, [fetchData])

  return {
    health,
    modelStatus,
    isLoading,
    error,
    refetch: fetchData,
  }
}
