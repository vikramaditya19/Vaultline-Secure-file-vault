import { apiClient } from '../api/client'
import { ENDPOINTS } from '../api/endpoints'

export const activityService = {
  async list() {
    return (await apiClient.get(ENDPOINTS.activity.list)).data.events
  },
}
