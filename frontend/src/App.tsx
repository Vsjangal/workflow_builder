import { useState } from 'react'
import { ExecutionList } from './components/ExecutionList'
import { ExecutionDetail } from './components/ExecutionDetail'
import { Activity } from 'lucide-react'

function App() {
  const [selectedExecutionId, setSelectedExecutionId] = useState<string>('')

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      <div className="bg-white border-b shadow-sm">
        <div className="container mx-auto py-6 px-4">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-primary/10 rounded-lg">
              <Activity className="h-7 w-7 text-primary" />
            </div>
            <div>
              <h1 className="text-3xl font-bold tracking-tight">X-Ray Dashboard</h1>
              <p className="text-sm text-muted-foreground mt-0.5">
                Debug multi-step workflows with complete decision transparency
              </p>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto py-6 px-4">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-1">
            <ExecutionList
              onSelectExecution={setSelectedExecutionId}
              selectedExecutionId={selectedExecutionId}
            />
          </div>

          <div className="lg:col-span-2">
            {selectedExecutionId ? (
              <ExecutionDetail 
                executionId={selectedExecutionId} 
                key={selectedExecutionId}
              />
            ) : (
              <div className="bg-white rounded-lg border shadow-sm p-12 text-center">
                <div className="max-w-md mx-auto">
                  <Activity className="h-16 w-16 text-muted-foreground/50 mx-auto mb-4" />
                  <h3 className="text-lg font-semibold mb-2">No Execution Selected</h3>
                  <p className="text-muted-foreground mb-6">
                    Select an execution from the list to view its complete decision trail.
                  </p>
                  <div className="text-xs text-muted-foreground bg-muted p-3 rounded text-left">
                    <div className="font-medium mb-2">Run demos from the command line:</div>
                    <code className="block bg-background p-2 rounded mt-1 font-mono">
                      cd backend && python demo/competitor_selection.py
                    </code>
                    <code className="block bg-background p-2 rounded mt-1 font-mono">
                      cd backend && python demo/fraud_detection.py
                    </code>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default App

