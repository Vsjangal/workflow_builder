import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api'

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface ExecutionSummary {
  execution_id: string
  start_time: string
  end_time: string | null
  duration_seconds: number | null
  step_count: number
}

export interface Step {
  step: string
  timestamp: string
  input?: any
  output?: any
  reasoning?: string
  filters_applied?: any
  evaluations?: any[]
  ranking_criteria?: any
  ranked_candidates?: any[]
  selection?: any
}

export interface Execution {
  execution_id: string
  start_time: string
  end_time: string | null
  duration_seconds: number | null
  steps: Step[]
  metadata?: any
}

export const executionsApi = {
  list: async (): Promise<ExecutionSummary[]> => {
    const response = await api.get('/executions/')
    return response.data
  },

  get: async (executionId: string): Promise<Execution> => {
    const response = await api.get(`/executions/${executionId}/`)
    return response.data
  },

  delete: async (executionId: string): Promise<void> => {
    await api.delete(`/executions/${executionId}/delete/`)
  },

  runDemo: async (demoType: string = 'competitor_selection', demoData?: any): Promise<{ execution_id: string; [key: string]: any }> => {
    const payload: any = { demo_type: demoType }
    
    if (demoType === 'competitor_selection') {
      payload.reference_product = demoData
    } else if (demoType === 'approval_workflow') {
      payload.request_data = demoData
    } else if (demoType === 'etl_pipeline') {
      payload.source_config = demoData?.source_config
      payload.destination_config = demoData?.destination_config
    } else if (demoType === 'fraud_detection') {
      payload.transaction = demoData?.transaction
      payload.user_history = demoData?.user_history
    }
    
    const response = await api.post('/demo/run/', payload)
    return response.data
  },
}

