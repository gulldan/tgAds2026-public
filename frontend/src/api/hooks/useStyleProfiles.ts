import { useCallback, useEffect, useState } from "react"
import { apiClient } from "../client"
import type { ApiError, StyleProfile, StyleProfileCreate } from "../types"

interface UseStyleProfilesReturn {
  profiles: StyleProfile[]
  isLoading: boolean
  error: ApiError | null
  refetch: () => Promise<void>
  createProfile: (profile: StyleProfileCreate) => Promise<StyleProfile | null>
  updateProfile: (profile: StyleProfileCreate) => Promise<StyleProfile | null>
  deleteProfile: (key: string) => Promise<boolean>
  resetProfile: (key: string) => Promise<StyleProfile | null>
  isUpdating: boolean
}

export function useStyleProfiles(): UseStyleProfilesReturn {
  const [profiles, setProfiles] = useState<StyleProfile[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [isUpdating, setIsUpdating] = useState(false)
  const [error, setError] = useState<ApiError | null>(null)

  const fetchProfiles = useCallback(async () => {
    setIsLoading(true)
    setError(null)
    try {
      const response = await apiClient.listStyleProfiles()
      setProfiles(response.data.profiles)
    } catch (err) {
      setError(err as ApiError)
    } finally {
      setIsLoading(false)
    }
  }, [])

  const createProfile = useCallback(
    async (profile: StyleProfileCreate): Promise<StyleProfile | null> => {
      setIsUpdating(true)
      setError(null)
      try {
        const response = await apiClient.upsertStyleProfile(profile)
        // Add to local state
        setProfiles((prev) => [...prev, response.data])
        return response.data
      } catch (err) {
        setError(err as ApiError)
        return null
      } finally {
        setIsUpdating(false)
      }
    },
    [],
  )

  const updateProfile = useCallback(
    async (profile: StyleProfileCreate): Promise<StyleProfile | null> => {
      setIsUpdating(true)
      setError(null)
      try {
        const response = await apiClient.upsertStyleProfile(profile)
        // Update local state
        setProfiles((prev) => prev.map((p) => (p.key === profile.key ? response.data : p)))
        return response.data
      } catch (err) {
        setError(err as ApiError)
        return null
      } finally {
        setIsUpdating(false)
      }
    },
    [],
  )

  const deleteProfile = useCallback(async (key: string): Promise<boolean> => {
    setIsUpdating(true)
    setError(null)
    try {
      await apiClient.deleteStyleProfile(key)
      // Remove from local state
      setProfiles((prev) => prev.filter((p) => p.key !== key))
      return true
    } catch (err) {
      setError(err as ApiError)
      return false
    } finally {
      setIsUpdating(false)
    }
  }, [])

  const resetProfile = useCallback(async (key: string): Promise<StyleProfile | null> => {
    setIsUpdating(true)
    setError(null)
    try {
      const response = await apiClient.resetStyleProfile(key)
      // Update local state
      setProfiles((prev) => prev.map((p) => (p.key === key ? response.data : p)))
      return response.data
    } catch (err) {
      setError(err as ApiError)
      return null
    } finally {
      setIsUpdating(false)
    }
  }, [])

  useEffect(() => {
    fetchProfiles()
  }, [fetchProfiles])

  return {
    profiles,
    isLoading,
    error,
    refetch: fetchProfiles,
    createProfile,
    updateProfile,
    deleteProfile,
    resetProfile,
    isUpdating,
  }
}
