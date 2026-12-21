
import { useEffect, useState } from 'react'

const API_URL = 'http://127.0.0.1:8000'
const WORKLOAD_URL = 'http://127.0.0.1:8001'

function App() {
  const [pidInput, setPidInput] = useState('5408')
  const [activePid, setActivePid] = useState('5408')

  const [processData, setProcessData] = useState(null)
  const [connectionStatus, setConnectionStatus] = useState('Connecting')

  const [blockers, setBlockers] = useState([])
  const [blockerError, setBlockerError] = useState('')

  const [profileLoading, setProfileLoading] = useState(false)
  const [profileResult, setProfileResult] = useState(null)
  const [profileError, setProfileError] = useState('')

  const [threadDump, setThreadDump] = useState('')
  const [threadSearch, setThreadSearch] = useState('')
  const [threadLoading, setThreadLoading] = useState(false)
  const [threadError, setThreadError] = useState('')

  const [asyncTasks, setAsyncTasks] = useState('')
  const [asyncSearch, setAsyncSearch] = useState('')
  const [asyncLoading, setAsyncLoading] = useState(false)
  const [asyncError, setAsyncError] = useState('')

  // Hung Process Detector
  const [hungResult, setHungResult] = useState(null)
  const [hungThreadDump, setHungThreadDump] = useState('')
  const [hungLoading, setHungLoading] = useState(false)
  const [hungError, setHungError] = useState('')

  // Hung Process Event History
  const [hungHistory, setHungHistory] = useState([])
  const [historyError, setHistoryError] = useState('')

  // Hung Process Incident Analytics
  const [hungAnalytics, setHungAnalytics] = useState(null)
  const [analyticsError, setAnalyticsError] = useState('')

  // Recovery Trends
  const [recoveryTrends, setRecoveryTrends] = useState([])
  const [trendError, setTrendError] = useState('')

  // Predictive Hung Process Detection
  const [predictionData, setPredictionData] = useState(null)
  const [predictionError, setPredictionError] = useState('')

  // Persistent Predictive Risk Alerts
  const [riskAlerts, setRiskAlerts] = useState([])
  const [alertError, setAlertError] = useState('')

  // Real-Time Risk Notifications
  const [realtimeAlerts, setRealtimeAlerts] = useState([])
  const [riskSocketStatus, setRiskSocketStatus] = useState('Connecting')

  // --------------------------------------------------
  // Dashboard Styles
  // --------------------------------------------------

  const styles = {
    page: {
      minHeight: '100vh',
      background: '#0b1120',
      color: '#e5e7eb',
      padding: '28px',
      fontFamily: 'Arial, sans-serif'
    },
    container: {
      maxWidth: '1200px',
      margin: 'auto'
    },
    panel: {
      background: '#151f32',
      border: '1px solid #26344c',
      borderRadius: '12px',
      padding: '22px',
      marginBottom: '20px'
    },
    heading: {
      color: '#ffffff',
      marginTop: '0'
    },
    muted: {
      color: '#9ca3af',
      fontSize: '14px'
    },
    input: {
      padding: '11px',
      borderRadius: '7px',
      border: '1px solid #475569',
      background: '#0b1120',
      color: 'white',
      marginRight: '10px',
      marginBottom: '8px'
    },
    button: {
      padding: '11px 16px',
      borderRadius: '7px',
      border: 'none',
      background: '#2563eb',
      color: 'white',
      cursor: 'pointer',
      marginRight: '8px',
      marginBottom: '8px'
    },
    output: {
      background: '#080d18',
      border: '1px solid #334155',
      borderRadius: '8px',
      padding: '15px',
      overflowX: 'auto',
      whiteSpace: 'pre-wrap',
      overflowWrap: 'anywhere',
      color: '#cbd5e1',
      maxHeight: '450px',
      overflowY: 'auto',
      fontSize: '12px',
      lineHeight: '1.6'
    },
    metric: {
      background: '#0b1120',
      padding: '17px',
      borderRadius: '9px',
      border: '1px solid #334155'
    },
    error: {
      color: '#f87171',
      marginTop: '12px'
    },
    success: {
      color: '#4ade80'
    },
    table: {
      width: '100%',
      borderCollapse: 'collapse',
      textAlign: 'left'
    },
    th: {
      padding: '12px',
      color: '#93c5fd'
    },
    td: {
      padding: '12px',
      borderTop: '1px solid #334155'
    }
  }

  // --------------------------------------------------
  // Live Process Monitoring WebSocket
  // --------------------------------------------------

  useEffect(() => {
    if (!activePid) return

    let socket
    let reconnectTimer
    let stopped = false

    const connect = () => {
      if (stopped) return

      socket = new WebSocket(
        `ws://127.0.0.1:8000/ws/process/${activePid}`
      )

      socket.onopen = () => {
        setConnectionStatus('Connected')
      }

      socket.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)

          if (data.error) {
            setConnectionStatus('Error')
          } else {
            setProcessData(data)
          }
        } catch {
          console.error('Invalid process WebSocket response')
        }
      }

      socket.onerror = () => {
        setConnectionStatus('Connection Error')
      }

      socket.onclose = () => {
        if (!stopped) {
          setConnectionStatus('Disconnected')
          reconnectTimer = setTimeout(connect, 3000)
        }
      }
    }

    connect()

    return () => {
      stopped = true
      clearTimeout(reconnectTimer)

      if (socket) {
        socket.onclose = null
        socket.close()
      }
    }
  }, [activePid])

  // --------------------------------------------------
  // Real-Time Predictive Risk Notifications WebSocket
  // --------------------------------------------------

  useEffect(() => {
    if (!activePid) return

    let socket
    let reconnectTimer
    let stopped = false

    const connectRiskSocket = () => {
      if (stopped) return

      socket = new WebSocket(
        `ws://127.0.0.1:8000/ws/risk-alerts/${activePid}`
      )

      socket.onopen = () => {
        setRiskSocketStatus('Connected')
      }

      socket.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)

          if (data.event === 'connected') {
            console.log('Risk notification WebSocket connected')
            return
          }

          if (data.event === 'risk_alert') {
            setRealtimeAlerts(previous => [
              data,
              ...previous
            ].slice(0, 20))

            console.log('New risk notification:', data)
          }
        } catch (error) {
          console.error('Invalid risk notification:', error)
        }
      }

      socket.onerror = () => {
        setRiskSocketStatus('Connection Error')
      }

      socket.onclose = () => {
        if (!stopped) {
          setRiskSocketStatus('Disconnected')
          reconnectTimer = setTimeout(connectRiskSocket, 3000)
        }
      }
    }

    setRealtimeAlerts([])
    setRiskSocketStatus('Connecting')

    connectRiskSocket()

    return () => {
      stopped = true
      clearTimeout(reconnectTimer)

      if (socket) {
        socket.onclose = null
        socket.close()
      }
    }
  }, [activePid])

  // --------------------------------------------------
  // Event-Loop Blocker Monitoring
  // --------------------------------------------------

  useEffect(() => {
    const fetchBlockers = async () => {
      try {
        const response = await fetch(`${WORKLOAD_URL}/blockers`)

        if (!response.ok) {
          throw new Error('Unable to fetch blocker information')
        }

        const data = await response.json()
        setBlockers(data.events || [])
        setBlockerError('')
      } catch (error) {
        setBlockerError(error.message)
      }
    }

    fetchBlockers()

    const timer = setInterval(fetchBlockers, 2000)

    return () => clearInterval(timer)
  }, [])

  // --------------------------------------------------
  // Automatic Hung Process Status Monitoring
  // --------------------------------------------------

  useEffect(() => {
    if (!activePid) return

    let stopped = false

    const fetchHungStatus = async () => {
      try {
        const response = await fetch(
          `${API_URL}/hung-process-status/${activePid}`
        )

        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.detail || 'Status check failed')
        }

        if (!stopped) {
          setHungResult(data)
          setHungError('')
        }
      } catch (error) {
        if (!stopped) setHungError(error.message)
      }
    }

    fetchHungStatus()

    const timer = setInterval(fetchHungStatus, 3000)

    return () => {
      stopped = true
      clearInterval(timer)
    }
  }, [activePid])

  // --------------------------------------------------
  // Automatic Hung Process Event History
  // --------------------------------------------------

  useEffect(() => {
    if (!activePid) return

    let stopped = false

    const fetchHungHistory = async () => {
      try {
        const response = await fetch(
          `${API_URL}/hung-process-history/${activePid}`
        )

        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.detail || 'History fetch failed')
        }

        if (!stopped) {
          setHungHistory(data.events || [])
          setHistoryError('')
        }
      } catch (error) {
        if (!stopped) setHistoryError(error.message)
      }
    }

    fetchHungHistory()

    const timer = setInterval(fetchHungHistory, 3000)

    return () => {
      stopped = true
      clearInterval(timer)
    }
  }, [activePid])

  // --------------------------------------------------
  // Automatic Hung Process Incident Analytics
  // --------------------------------------------------

  useEffect(() => {
    if (!activePid) return

    let stopped = false

    const fetchAnalytics = async () => {
      try {
        const response = await fetch(
          `${API_URL}/hung-process-analytics/${activePid}`
        )

        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.detail || 'Analytics fetch failed')
        }

        if (!stopped) {
          setHungAnalytics(data)
          setAnalyticsError('')
        }
      } catch (error) {
        if (!stopped) setAnalyticsError(error.message)
      }
    }

    setHungAnalytics(null)
    fetchAnalytics()

    const timer = setInterval(fetchAnalytics, 3000)

    return () => {
      stopped = true
      clearInterval(timer)
    }
  }, [activePid])

  // --------------------------------------------------
  // Automatic Recovery Trend Monitoring
  // --------------------------------------------------

  useEffect(() => {
    if (!activePid) return

    let stopped = false

    const fetchRecoveryTrends = async () => {
      try {
        const response = await fetch(
          `${API_URL}/hung-process-recovery-trends/${activePid}?days=7`
        )

        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.detail || 'Recovery trend fetch failed')
        }

        if (!stopped) {
          setRecoveryTrends(data.trends || [])
          setTrendError('')
        }
      } catch (error) {
        if (!stopped) setTrendError(error.message)
      }
    }

    setRecoveryTrends([])
    fetchRecoveryTrends()

    const timer = setInterval(fetchRecoveryTrends, 3000)

    return () => {
      stopped = true
      clearInterval(timer)
    }
  }, [activePid])

  // --------------------------------------------------
  // Automatic Predictive Hung Process Monitoring
  // --------------------------------------------------

  useEffect(() => {
    if (!activePid) return

    let stopped = false

    const fetchPrediction = async () => {
      try {
        const response = await fetch(
          `${API_URL}/hung-process-prediction/${activePid}`
        )

        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.detail || 'Prediction fetch failed')
        }

        if (!stopped) {
          setPredictionData(data)
          setPredictionError('')
        }
      } catch (error) {
        if (!stopped) setPredictionError(error.message)
      }
    }

    setPredictionData(null)
    setPredictionError('')

    fetchPrediction()

    const timer = setInterval(fetchPrediction, 3000)

    return () => {
      stopped = true
      clearInterval(timer)
    }
  }, [activePid])

  // --------------------------------------------------
  // Automatic Persistent Predictive Risk Alert History
  // --------------------------------------------------

  useEffect(() => {
    if (!activePid) return

    let stopped = false

    const fetchRiskAlerts = async () => {
      try {
        const response = await fetch(
          `${API_URL}/risk-alerts/${activePid}`
        )

        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.detail || 'Alert history fetch failed')
        }

        if (!stopped) {
          setRiskAlerts(data.alerts || [])
          setAlertError('')
        }
      } catch (error) {
        if (!stopped) setAlertError(error.message)
      }
    }

    setRiskAlerts([])
    setAlertError('')

    fetchRiskAlerts()

    const timer = setInterval(fetchRiskAlerts, 3000)

    return () => {
      stopped = true
      clearInterval(timer)
    }
  }, [activePid])

  // --------------------------------------------------
  // Change Monitored PID
  // --------------------------------------------------

  const handleSubmit = (event) => {
    event.preventDefault()

    const value = pidInput.trim()

    if (!/^\d+$/.test(value) || Number(value) <= 0) {
      alert('Please enter a valid positive PID')
      return
    }

    setActivePid(value)
    setProcessData(null)

    setThreadDump('')
    setThreadSearch('')
    setThreadError('')

    setAsyncTasks('')
    setAsyncSearch('')
    setAsyncError('')

    setProfileResult(null)
    setProfileError('')

    setHungResult(null)
    setHungThreadDump('')
    setHungError('')

    setHungHistory([])
    setHistoryError('')

    setHungAnalytics(null)
    setAnalyticsError('')

    setRecoveryTrends([])
    setTrendError('')

    setPredictionData(null)
    setPredictionError('')

    setRiskAlerts([])
    setAlertError('')

    setRealtimeAlerts([])
  }

  // --------------------------------------------------
  // Differential Flamegraph
  // --------------------------------------------------

  const generateProfile = async () => {
    setProfileLoading(true)
    setProfileError('')
    setProfileResult(null)

    try {
      const response = await fetch(
        `${API_URL}/profiles/differential/${activePid}`,
        { method: 'POST' }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Profile generation failed')
      }

      setProfileResult(data)
    } catch (error) {
      setProfileError(error.message)
    } finally {
      setProfileLoading(false)
    }
  }

  // --------------------------------------------------
  // Thread Dump Capture
  // --------------------------------------------------

  const captureThreadDump = async () => {
    setThreadLoading(true)
    setThreadError('')
    setThreadDump('')

    try {
      const response = await fetch(
        `${API_URL}/threads/${activePid}`
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Thread dump failed')
      }

      setThreadDump(data.thread_dump || '')
    } catch (error) {
      setThreadError(error.message)
    } finally {
      setThreadLoading(false)
    }
  }

  // --------------------------------------------------
  // Asyncio Task Capture
  // --------------------------------------------------

  const captureAsyncTasks = async () => {
    setAsyncLoading(true)
    setAsyncError('')
    setAsyncTasks('')

    try {
      const response = await fetch(
        `${API_URL}/async-tasks/${activePid}`
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Async task capture failed')
      }

      setAsyncTasks(
        data.async_tasks || 'No async task information returned.'
      )
    } catch (error) {
      setAsyncError(error.message)
    } finally {
      setAsyncLoading(false)
    }
  }

  // --------------------------------------------------
  // Manual Detailed Hung Process Check
  // --------------------------------------------------

  const checkHungProcess = async () => {
    setHungLoading(true)
    setHungError('')

    try {
      const response = await fetch(
        `${API_URL}/hung-process/${activePid}`
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Hung process check failed')
      }

      setHungResult(data)
      setHungThreadDump(
        data.thread_dump?.thread_dump || ''
      )
    } catch (error) {
      setHungError(error.message)
    } finally {
      setHungLoading(false)
    }
  }

  // --------------------------------------------------
  // Search Filters
  // --------------------------------------------------

  const filteredThreadDump = threadDump
    .split('\n')
    .filter(line =>
      line.toLowerCase().includes(threadSearch.toLowerCase())
    )
    .join('\n')

  const filteredAsyncTasks = asyncTasks
    .split('\n')
    .filter(line =>
      line.toLowerCase().includes(asyncSearch.toLowerCase())
    )
    .join('\n')

  // --------------------------------------------------
  // Recovery Performance Insights
  // --------------------------------------------------

  const totalIncidents = recoveryTrends.reduce(
    (sum, day) => sum + day.total_incidents,
    0
  )

  const totalRecoveries = recoveryTrends.reduce(
    (sum, day) => sum + day.recovered_incidents,
    0
  )

  const recoverySuccessRate = totalIncidents > 0
    ? ((totalRecoveries / totalIncidents) * 100).toFixed(2)
    : '0.00'

  const incidentFrequency = (
    totalIncidents / (recoveryTrends.length || 7)
  ).toFixed(2)

  const recoveryDays = recoveryTrends.filter(
    day => day.recovered_incidents > 0
  )

  const bestRecoveryDay = recoveryDays.length > 0
    ? recoveryDays.reduce((best, day) =>
        day.average_recovery_time_seconds <
        best.average_recovery_time_seconds ? day : best
      )
    : null

  const worstRecoveryDay = recoveryDays.length > 0
    ? recoveryDays.reduce((worst, day) =>
        day.average_recovery_time_seconds >
        worst.average_recovery_time_seconds ? day : worst
      )
    : null

  // --------------------------------------------------
  // Reusable Table Header
  // --------------------------------------------------

  const TableHeader = ({ children }) => (
    <th style={styles.th}>{children}</th>
  )

  // --------------------------------------------------
  // Dashboard UI
  // --------------------------------------------------

  return (
    <div style={styles.page}>
      <div style={styles.container}>

        {/* Header */}
        <header style={{ marginBottom: '28px' }}>
          <h1 style={{ color: '#60a5fa', fontSize: '32px' }}>
            TachyonPulse
          </h1>

          <p style={styles.muted}>
            Zero-Overhead Production Async & Thread Profiler
          </p>

          <p style={styles.muted}>
            Live Performance Monitoring Dashboard
          </p>
        </header>

        {/* Process Selection */}
        <section style={styles.panel}>
          <h2 style={styles.heading}>Process Selection</h2>

          <form onSubmit={handleSubmit}>
            <input
              style={styles.input}
              type="number"
              min="1"
              value={pidInput}
              onChange={event => setPidInput(event.target.value)}
              placeholder="Enter Process ID"
            />

            <button style={styles.button} type="submit">
              Monitor Process
            </button>
          </form>

          <p style={styles.muted}>Active PID: {activePid}</p>

          <p style={styles.muted}>
            Process WebSocket Status:{' '}
            <strong style={{
              color: connectionStatus === 'Connected'
                ? '#4ade80'
                : '#fbbf24'
            }}>
              {connectionStatus}
            </strong>
          </p>

          <p style={styles.muted}>
            Risk Notification WebSocket Status:{' '}
            <strong style={{
              color: riskSocketStatus === 'Connected'
                ? '#4ade80'
                : '#fbbf24'
            }}>
              {riskSocketStatus}
            </strong>
          </p>
        </section>

        {/* Recovery Trend Analysis */}
        <section style={styles.panel}>
          <h2 style={styles.heading}>
            Hung Process Recovery Trend Analysis
          </h2>

          <p style={styles.muted}>
            Daily incident and recovery trends for PID {activePid}.
            Showing the last 7 days.
          </p>

          {trendError && (
            <p style={styles.error}>{trendError}</p>
          )}

          {!trendError && recoveryTrends.length === 0 && (
            <p style={styles.muted}>Loading recovery trends...</p>
          )}

          {recoveryTrends.length > 0 && (
            <>
              <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
                gap: '14px',
                marginBottom: '20px'
              }}>
                <div style={styles.metric}>
                  <p style={styles.muted}>7-Day Incidents</p>
                  <h2>{totalIncidents}</h2>
                </div>

                <div style={styles.metric}>
                  <p style={styles.muted}>7-Day Recoveries</p>
                  <h2 style={styles.success}>{totalRecoveries}</h2>
                </div>

                <div style={styles.metric}>
                  <p style={styles.muted}>
                    Average Daily Recovery Time
                  </p>
                  <h2>
                    {(() => {
                      const activeDays = recoveryTrends.filter(
                        day => day.recovered_incidents > 0
                      )

                      return activeDays.length
                        ? (
                            activeDays.reduce(
                              (sum, day) =>
                                sum + day.average_recovery_time_seconds,
                              0
                            ) / activeDays.length
                          ).toFixed(2)
                        : '0.00'
                    })()} sec
                  </h2>
                </div>
              </div>

              <h3>Daily Incident Trends</h3>

              {(() => {
                const maxValue = Math.max(
                  1,
                  ...recoveryTrends.flatMap(day => [
                    day.total_incidents,
                    day.recovered_incidents
                  ])
                )

                return (
                  <div style={{
                    display: 'grid',
                    gridTemplateColumns: 'repeat(7, minmax(0, 1fr))',
                    gap: '10px',
                    alignItems: 'end',
                    minHeight: '220px',
                    padding: '15px 5px',
                    background: '#0b1120',
                    borderRadius: '9px',
                    border: '1px solid #334155'
                  }}>
                    {recoveryTrends.map(day => (
                      <div
                        key={day.date}
                        style={{
                          display: 'flex',
                          flexDirection: 'column',
                          alignItems: 'center',
                          justifyContent: 'flex-end',
                          height: '190px',
                          minWidth: 0
                        }}
                      >
                        <div style={{
                          display: 'flex',
                          alignItems: 'flex-end',
                          gap: '4px',
                          height: '145px'
                        }}>
                          <div
                            title={`Incidents: ${day.total_incidents}`}
                            style={{
                              width: '17px',
                              height: `${Math.max(
                                3,
                                day.total_incidents / maxValue * 135
                              )}px`,
                              background: '#3b82f6',
                              borderRadius: '4px 4px 0 0'
                            }}
                          />

                          <div
                            title={`Recovered: ${day.recovered_incidents}`}
                            style={{
                              width: '17px',
                              height: `${Math.max(
                                3,
                                day.recovered_incidents / maxValue * 135
                              )}px`,
                              background: '#22c55e',
                              borderRadius: '4px 4px 0 0'
                            }}
                          />
                        </div>

                        <p style={{
                          fontSize: '10px',
                          color: '#cbd5e1',
                          marginTop: '10px',
                          textAlign: 'center'
                        }}>
                          {day.date.slice(5)}
                        </p>
                      </div>
                    ))}
                  </div>
                )
              })()}

              <div style={{
                display: 'flex',
                gap: '20px',
                flexWrap: 'wrap',
                marginTop: '15px'
              }}>
                <span style={styles.muted}>
                  <span style={{ color: '#3b82f6' }}>■</span>
                  {' '}Total Incidents
                </span>

                <span style={styles.muted}>
                  <span style={{ color: '#22c55e' }}>■</span>
                  {' '}Recovered Incidents
                </span>
              </div>

              <h3 style={{ marginTop: '25px' }}>
                Daily Recovery Time
              </h3>

              <div style={{ overflowX: 'auto' }}>
                <table style={styles.table}>
                  <thead>
                    <tr>
                      <TableHeader>Date</TableHeader>
                      <TableHeader>Incidents</TableHeader>
                      <TableHeader>Recovered</TableHeader>
                      <TableHeader>Avg Recovery Time</TableHeader>
                    </tr>
                  </thead>

                  <tbody>
                    {recoveryTrends.map(day => (
                      <tr key={day.date}>
                        <td style={styles.td}>{day.date}</td>
                        <td style={styles.td}>{day.total_incidents}</td>
                        <td style={{
                          ...styles.td,
                          color: '#4ade80'
                        }}>
                          {day.recovered_incidents}
                        </td>
                        <td style={styles.td}>
                          {day.average_recovery_time_seconds} sec
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}

          <p style={styles.muted}>
            Recovery trends automatically refresh every 3 seconds.
          </p>
        </section>

        {/* Recovery Performance Insights */}
        <section style={styles.panel}>
          <h2 style={styles.heading}>
            Recovery Performance Insights
          </h2>

          <p style={styles.muted}>
            Recovery performance summary for PID {activePid}.
          </p>

          {recoveryTrends.length > 0 && (
            <>
              <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
                gap: '14px'
              }}>
                <div style={styles.metric}>
                  <p style={styles.muted}>Recovery Success Rate</p>
                  <h2 style={styles.success}>
                    {recoverySuccessRate}%
                  </h2>
                </div>

                <div style={styles.metric}>
                  <p style={styles.muted}>Average Incidents Per Day</p>
                  <h2>{incidentFrequency}</h2>
                </div>

                <div style={styles.metric}>
                  <p style={styles.muted}>Best Recovery Day</p>
                  <h2 style={styles.success}>
                    {bestRecoveryDay ? bestRecoveryDay.date : 'No Data'}
                  </h2>
                  <p style={styles.muted}>
                    {bestRecoveryDay
                      ? `${bestRecoveryDay.average_recovery_time_seconds} sec`
                      : 'No recoveries recorded'}
                  </p>
                </div>

                <div style={styles.metric}>
                  <p style={styles.muted}>Worst Recovery Day</p>
                  <h2 style={{ color: '#f87171' }}>
                    {worstRecoveryDay ? worstRecoveryDay.date : 'No Data'}
                  </h2>
                  <p style={styles.muted}>
                    {worstRecoveryDay
                      ? `${worstRecoveryDay.average_recovery_time_seconds} sec`
                      : 'No recoveries recorded'}
                  </p>
                </div>
              </div>

              <div style={{
                ...styles.metric,
                marginTop: '18px'
              }}>
                <h3>Overall Recovery Performance</h3>

                <h2 style={{
                  color: totalIncidents === 0
                    ? '#fbbf24'
                    : Number(recoverySuccessRate) >= 90
                    ? '#4ade80'
                    : Number(recoverySuccessRate) >= 70
                    ? '#fbbf24'
                    : '#f87171'
                }}>
                  {totalIncidents === 0
                    ? 'No Incident Data'
                    : Number(recoverySuccessRate) >= 90
                    ? 'Excellent'
                    : Number(recoverySuccessRate) >= 70
                    ? 'Good'
                    : 'Needs Improvement'}
                </h2>

                <p style={styles.muted}>
                  {totalRecoveries} of {totalIncidents} incidents recovered
                  successfully during the last 7 days.
                </p>
              </div>
            </>
          )}

          <p style={styles.muted}>
            Insights automatically update with recovery trends.
          </p>
        </section>

        {/* Predictive Hung Process Monitoring */}
        <section style={styles.panel}>
          <h2 style={styles.heading}>
            Predictive Hung Process Monitoring
          </h2>

          <p style={styles.muted}>
            Analyzes heartbeat history and estimates the risk of
            process unresponsiveness for PID {activePid}.
          </p>

          {predictionError && (
            <p style={styles.error}>{predictionError}</p>
          )}

          {!predictionData && !predictionError && (
            <p style={styles.muted}>
              Loading predictive analysis...
            </p>
          )}

          {predictionData && (
            <>
              {(() => {
                const riskColor =
                  predictionData.risk_level === 'High'
                    ? '#f87171'
                    : predictionData.risk_level === 'Medium'
                    ? '#fbbf24'
                    : '#4ade80'

                return (
                  <>
                    <div style={{
                      display: 'grid',
                      gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
                      gap: '14px',
                      marginTop: '20px'
                    }}>
                      <div style={styles.metric}>
                        <p style={styles.muted}>Risk Score</p>
                        <h1 style={{
                          color: riskColor,
                          fontSize: '38px'
                        }}>
                          {predictionData.risk_score}/100
                        </h1>

                        <div style={{
                          height: '10px',
                          background: '#334155',
                          borderRadius: '10px',
                          overflow: 'hidden'
                        }}>
                          <div style={{
                            width: `${Math.min(
                              100,
                              Math.max(0, predictionData.risk_score)
                            )}%`,
                            height: '100%',
                            background: riskColor,
                            transition: 'width 0.4s'
                          }} />
                        </div>
                      </div>

                      <div style={styles.metric}>
                        <p style={styles.muted}>Risk Level</p>
                        <h2 style={{ color: riskColor }}>
                          {predictionData.risk_level}
                        </h2>
                      </div>

                      <div style={styles.metric}>
                        <p style={styles.muted}>Heartbeat Delay</p>
                        <h2>
                          {predictionData.heartbeat_delay_seconds} sec
                        </h2>
                      </div>

                      <div style={styles.metric}>
                        <p style={styles.muted}>Timeout Threshold</p>
                        <h2>
                          {predictionData.timeout_seconds} sec
                        </h2>
                      </div>
                    </div>

                    <h3 style={{ marginTop: '25px' }}>
                      Heartbeat Analysis
                    </h3>

                    <div style={{
                      display: 'grid',
                      gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
                      gap: '14px'
                    }}>
                      <div style={styles.metric}>
                        <p style={styles.muted}>
                          Average Heartbeat Interval
                        </p>
                        <h2>
                          {predictionData.average_interval_seconds} sec
                        </h2>
                      </div>

                      <div style={styles.metric}>
                        <p style={styles.muted}>
                          Heartbeat Variability
                        </p>
                        <h2>
                          {predictionData.heartbeat_variability_seconds} sec
                        </h2>
                      </div>

                      <div style={styles.metric}>
                        <p style={styles.muted}>Heartbeat Samples</p>
                        <h2>{predictionData.heartbeat_samples}</h2>
                      </div>

                      <div style={styles.metric}>
                        <p style={styles.muted}>
                          Increasing Delay Trend
                        </p>
                        <h2 style={{
                          color: predictionData.trend_detected
                            ? '#f87171'
                            : '#4ade80'
                        }}>
                          {predictionData.trend_detected
                            ? 'Detected'
                            : 'Not Detected'}
                        </h2>
                      </div>
                    </div>

                    <div style={{
                      marginTop: '20px',
                      padding: '18px',
                      borderRadius: '9px',
                      border: `1px solid ${riskColor}`,
                      background: '#0b1120'
                    }}>
                      <h3 style={{ color: riskColor }}>
                        {predictionData.risk_level === 'High'
                          ? 'High Risk Alert'
                          : predictionData.risk_level === 'Medium'
                          ? 'Warning: Monitor Process'
                          : 'Process Appears Stable'}
                      </h3>

                      <p>{predictionData.prediction}</p>

                      <p style={styles.muted}>
                        Monitored PID: {predictionData.pid}
                      </p>

                      <p style={styles.muted}>
                        Last prediction check:{' '}
                        {predictionData.checked_at
                          ? new Date(
                              predictionData.checked_at
                            ).toLocaleString()
                          : 'N/A'}
                      </p>
                    </div>

                    <p style={styles.muted}>
                      Predictive analysis automatically refreshes every
                      3 seconds. Risk scores are heuristic estimates
                      based on heartbeat behavior.
                    </p>
                  </>
                )
              })()}
            </>
          )}
        </section>

        {/* Persistent Predictive Risk Alert History */}
        <section style={styles.panel}>
          <h2 style={styles.heading}>
            Predictive Risk Alert History
          </h2>

          <p style={styles.muted}>
            Persistent risk-level changes recorded in SQLite
            for PID {activePid}.
          </p>

          <h3>Total Alerts: {riskAlerts.length}</h3>

          {alertError && (
            <p style={styles.error}>{alertError}</p>
          )}

          {!alertError && riskAlerts.length === 0 && (
            <p style={styles.muted}>
              No predictive risk alerts recorded yet.
            </p>
          )}

          {riskAlerts.length > 0 && (
            <div style={{ overflowX: 'auto' }}>
              <table style={styles.table}>
                <thead>
                  <tr>
                    <TableHeader>ID</TableHeader>
                    <TableHeader>PID</TableHeader>
                    <TableHeader>Risk Level</TableHeader>
                    <TableHeader>Risk Score</TableHeader>
                    <TableHeader>Prediction</TableHeader>
                    <TableHeader>Timestamp</TableHeader>
                  </tr>
                </thead>

                <tbody>
                  {riskAlerts.map(alert => {
                    const riskColor =
                      alert.risk_level === 'High'
                        ? '#f87171'
                        : alert.risk_level === 'Medium'
                        ? '#fbbf24'
                        : '#4ade80'

                    return (
                      <tr key={alert.id}>
                        <td style={styles.td}>{alert.id}</td>
                        <td style={styles.td}>{alert.pid}</td>

                        <td style={{
                          ...styles.td,
                          color: riskColor,
                          fontWeight: 'bold'
                        }}>
                          {alert.risk_level}
                        </td>

                        <td style={{
                          ...styles.td,
                          color: riskColor
                        }}>
                          {alert.risk_score}/100
                        </td>

                        <td style={{
                          ...styles.td,
                          minWidth: '220px'
                        }}>
                          {alert.prediction}
                        </td>

                        <td style={{
                          ...styles.td,
                          minWidth: '160px'
                        }}>
                          {alert.timestamp
                            ? new Date(alert.timestamp).toLocaleString()
                            : 'N/A'}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}

          <p style={styles.muted}>
            Alert history automatically refreshes every 3 seconds.
            Records are stored persistently in SQLite.
          </p>
        </section>

        {/* Real-Time Risk Notifications */}
        <section style={styles.panel}>
          <h2 style={styles.heading}>
            Real-Time Risk Notifications
          </h2>

          <p style={styles.muted}>
            Live WebSocket notifications for monitored PID {activePid}.
          </p>

          <p style={styles.muted}>
            WebSocket Status:{' '}
            <strong style={{
              color: riskSocketStatus === 'Connected'
                ? '#4ade80'
                : '#fbbf24'
            }}>
              {riskSocketStatus}
            </strong>
          </p>

          <h3>
            Notifications Received: {realtimeAlerts.length}
          </h3>

          {realtimeAlerts.length === 0 && (
            <p style={styles.muted}>
              Waiting for real-time risk notifications...
            </p>
          )}

          {realtimeAlerts.map((alert, index) => {
            const riskColor =
              alert.risk_level === 'High'
                ? '#f87171'
                : alert.risk_level === 'Medium'
                ? '#fbbf24'
                : '#4ade80'

            return (
              <div
                key={`${alert.id}-${index}`}
                style={{
                  background: '#0b1120',
                  border: `1px solid ${riskColor}`,
                  borderRadius: '9px',
                  padding: '16px',
                  marginBottom: '12px'
                }}
              >
                <h3 style={{
                  color: riskColor,
                  marginTop: 0
                }}>
                  {alert.risk_level} Risk Notification
                </h3>

                <p>
                  <strong>Alert ID:</strong> {alert.id}
                </p>

                <p>
                  <strong>PID:</strong> {alert.pid}
                </p>

                <p>
                  <strong>Risk Score:</strong> {alert.risk_score}/100
                </p>

                <p>
                  <strong>Prediction:</strong> {alert.prediction}
                </p>

                <p style={styles.muted}>
                  {alert.timestamp
                    ? new Date(alert.timestamp).toLocaleString()
                    : 'N/A'}
                </p>
              </div>
            )
          })}

          <p style={styles.muted}>
            Notifications appear automatically when a new risk-level
            transition is detected and broadcast by the backend.
            The latest 20 notifications are displayed.
          </p>
        </section>

        {/* Live Process Monitoring */}
        <section style={styles.panel}>
          <h2 style={styles.heading}>Live Process Monitoring</h2>

          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
            gap: '14px'
          }}>
            <div style={styles.metric}>
              <p style={styles.muted}>CPU Usage</p>
              <h2>{processData?.cpu_percent ?? '—'}%</h2>
            </div>

            <div style={styles.metric}>
              <p style={styles.muted}>Memory Usage</p>
              <h2>
                {processData?.memory_mb != null
                  ? `${processData.memory_mb} MB`
                  : '—'}
              </h2>
            </div>

            <div style={styles.metric}>
              <p style={styles.muted}>Thread Count</p>
              <h2>{processData?.thread_count ?? '—'}</h2>
            </div>

            <div style={styles.metric}>
              <p style={styles.muted}>Process Name</p>
              <h3>{processData?.process_name ?? '—'}</h3>
            </div>
          </div>

          {processData && (
            <details style={{ marginTop: '18px' }}>
              <summary style={{ cursor: 'pointer' }}>
                View complete process snapshot
              </summary>

              <pre style={styles.output}>
                {JSON.stringify(processData, null, 2)}
              </pre>
            </details>
          )}
        </section>

        {/* Event Loop Blocker Detector */}
        <section style={styles.panel}>
          <h2 style={styles.heading}>
            Event-Loop Blocker Detector
          </h2>

          <p style={styles.muted}>
            Detects event-loop blocking events from the workload monitor.
          </p>

          {blockerError && (
            <p style={styles.error}>{blockerError}</p>
          )}

          <h3>Detected Blockers: {blockers.length}</h3>

          {blockers.length === 0 ? (
            <p style={styles.success}>
              No blocker events reported.
            </p>
          ) : (
            blockers.slice(-10).reverse().map((blocker, index) => (
              <pre key={index} style={styles.output}>
                {JSON.stringify(blocker, null, 2)}
              </pre>
            ))
          )}

          {blockers.length > 10 && (
            <p style={styles.muted}>
              Showing the latest 10 of {blockers.length} events.
            </p>
          )}
        </section>

        {/* Hung Process Detector */}
        <section style={styles.panel}>
          <h2 style={styles.heading}>Hung Process Detector</h2>

          <p style={styles.muted}>
            Automatically checks the last registered heartbeat every 3 seconds.
            Use the manual check to capture a detailed thread dump.
          </p>

          <p style={styles.muted}>
            Monitored PID: {activePid}
          </p>

          <p style={styles.muted}>
            Automatic refresh: Every 3 seconds
          </p>

          <button
            style={styles.button}
            onClick={checkHungProcess}
            disabled={hungLoading}
          >
            {hungLoading
              ? 'Checking Process...'
              : 'Check Hung Process & Capture Thread Dump'}
          </button>

          {hungError && (
            <p style={styles.error}>{hungError}</p>
          )}

          {hungResult && (
            <div style={{ marginTop: '18px' }}>
              <h3>
                Process Status:{' '}
                <span style={
                  hungResult.status === 'responsive'
                    ? styles.success
                    : hungResult.status === 'unresponsive'
                    ? styles.error
                    : { color: '#fbbf24' }
                }>
                  {hungResult.status?.toUpperCase()}
                </span>
              </h3>

              <p>PID: {hungResult.pid}</p>
              <p>Process: {hungResult.process_name || 'Unknown'}</p>

              <p>
                Seconds since heartbeat:{' '}
                {hungResult.seconds_since_heartbeat ?? 'N/A'}
              </p>

              <p>
                Timeout: {hungResult.timeout_seconds ?? 'N/A'} seconds
              </p>

              <p style={styles.muted}>
                Last checked: {hungResult.checked_at || 'N/A'}
              </p>

              {hungThreadDump && (
                <details open>
                  <summary style={{ cursor: 'pointer' }}>
                    View Automatically Captured Thread Dump
                  </summary>

                  <pre style={styles.output}>
                    {hungThreadDump}
                  </pre>
                </details>
              )}

              {hungResult.thread_dump_error && (
                <p style={styles.error}>
                  Thread dump error: {hungResult.thread_dump_error}
                </p>
              )}
            </div>
          )}
        </section>

        {/* Hung Process Event History */}
        <section style={styles.panel}>
          <h2 style={styles.heading}>
            Hung Process Event History
          </h2>

          <p style={styles.muted}>
            Historical unresponsive and recovery events for PID {activePid}.
          </p>

          <h3>Total Events: {hungHistory.length}</h3>

          {historyError && (
            <p style={styles.error}>{historyError}</p>
          )}

          {!historyError && hungHistory.length === 0 && (
            <p style={styles.muted}>
              No historical events recorded yet.
            </p>
          )}

          {hungHistory.length > 0 && (
            <div style={{ overflowX: 'auto' }}>
              <table style={styles.table}>
                <thead>
                  <tr>
                    <TableHeader>Event</TableHeader>
                    <TableHeader>PID</TableHeader>
                    <TableHeader>Timestamp</TableHeader>
                    <TableHeader>Duration</TableHeader>
                  </tr>
                </thead>

                <tbody>
                  {[...hungHistory].reverse().map((event, index) => (
                    <tr key={`${event.timestamp}-${index}`}>
                      <td style={styles.td}>
                        <strong style={{
                          color: event.event === 'recovered'
                            ? '#4ade80'
                            : '#f87171'
                        }}>
                          {event.event?.toUpperCase()}
                        </strong>
                      </td>

                      <td style={styles.td}>{event.pid}</td>

                      <td style={styles.td}>
                        {event.timestamp
                          ? new Date(event.timestamp).toLocaleString()
                          : 'N/A'}
                      </td>

                      <td style={styles.td}>
                        {event.duration_seconds != null
                          ? `${event.duration_seconds} seconds`
                          : 'N/A'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <p style={styles.muted}>
            History automatically refreshes every 3 seconds.
          </p>
        </section>

        {/* Hung Process Incident Analytics */}
        <section style={styles.panel}>
          <h2 style={styles.heading}>
            Hung Process Incident Analytics
          </h2>

          <p style={styles.muted}>
            Historical incident statistics for PID {activePid}.
          </p>

          {analyticsError && (
            <p style={styles.error}>{analyticsError}</p>
          )}

          {!hungAnalytics && !analyticsError && (
            <p style={styles.muted}>Loading analytics...</p>
          )}

          {hungAnalytics && (
            <div style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
              gap: '14px'
            }}>
              <div style={styles.metric}>
                <p style={styles.muted}>Total Incidents</p>
                <h2>{hungAnalytics.total_incidents}</h2>
              </div>

              <div style={styles.metric}>
                <p style={styles.muted}>Recovered Incidents</p>
                <h2 style={styles.success}>
                  {hungAnalytics.recovered_incidents}
                </h2>
              </div>

              <div style={styles.metric}>
                <p style={styles.muted}>Unresolved Incidents</p>
                <h2 style={{
                  color: hungAnalytics.unresolved_incidents > 0
                    ? '#f87171'
                    : '#4ade80'
                }}>
                  {hungAnalytics.unresolved_incidents}
                </h2>
              </div>

              <div style={styles.metric}>
                <p style={styles.muted}>Average Recovery Time</p>
                <h2>
                  {hungAnalytics.average_recovery_time_seconds} sec
                </h2>
              </div>

              <div style={styles.metric}>
                <p style={styles.muted}>
                  Longest Unresponsive Duration
                </p>
                <h2>
                  {hungAnalytics.longest_unresponsive_duration_seconds} sec
                </h2>
              </div>

              <div style={styles.metric}>
                <p style={styles.muted}>
                  Current Unresolved Duration
                </p>
                <h2>
                  {hungAnalytics.current_unresolved_duration_seconds} sec
                </h2>
              </div>
            </div>
          )}

          <p style={styles.muted}>
            Analytics automatically refreshes every 3 seconds.
          </p>
        </section>

        {/* Differential Flamegraph */}
        <section style={styles.panel}>
          <h2 style={styles.heading}>
            Differential Flamegraph Profiler
          </h2>

          <p style={styles.muted}>
            Capture and compare profiling snapshots for the selected process.
          </p>

          <button
            style={styles.button}
            onClick={generateProfile}
            disabled={profileLoading}
          >
            {profileLoading
              ? 'Generating Profile...'
              : 'Generate Differential Flamegraph'}
          </button>

          <button
            style={styles.button}
            onClick={() => window.open(
              `${API_URL}/profiles/report`,
              '_blank'
            )}
          >
            Open HTML Report
          </button>

          {profileError && (
            <p style={styles.error}>{profileError}</p>
          )}

          {profileResult && (
            <div>
              <h3 style={styles.success}>Profile Generated</h3>

              <pre style={styles.output}>
                {JSON.stringify(profileResult, null, 2)}
              </pre>
            </div>
          )}
        </section>

        {/* Thread Dump Analyzer */}
        <section style={styles.panel}>
          <h2 style={styles.heading}>Thread Dump Analyzer</h2>

          <p style={styles.muted}>
            Capture operating-system thread stack traces for the selected PID.
          </p>

          <button
            style={styles.button}
            onClick={captureThreadDump}
            disabled={threadLoading}
          >
            {threadLoading
              ? 'Capturing Thread Dump...'
              : 'Capture Thread Dump'}
          </button>

          {threadError && (
            <p style={styles.error}>Thread dump error: {threadError}</p>
          )}

          {threadDump && (
            <div style={{ marginTop: '18px' }}>
              <h3>Thread Stack Traces</h3>

              <input
                style={{ ...styles.input, width: '90%' }}
                type="text"
                value={threadSearch}
                onChange={event => setThreadSearch(event.target.value)}
                placeholder="Search thread dump..."
              />

              <p style={styles.muted}>
                {threadDump.split('\n').length} total lines
              </p>

              <pre style={styles.output}>
                {filteredThreadDump || 'No matching lines found.'}
              </pre>
            </div>
          )}
        </section>

        {/* Asyncio Task Analyzer */}
        <section style={styles.panel}>
          <h2 style={styles.heading}>Asyncio Task Analyzer</h2>

          <p style={styles.muted}>
            Capture running and waiting asyncio task stack information
            for the selected process.
          </p>

          <button
            style={styles.button}
            onClick={captureAsyncTasks}
            disabled={asyncLoading}
          >
            {asyncLoading
              ? 'Capturing Async Tasks...'
              : 'Capture Asyncio Tasks'}
          </button>

          {asyncError && (
            <p style={styles.error}>Async task error: {asyncError}</p>
          )}

          {asyncTasks && (
            <div style={{ marginTop: '18px' }}>
              <h3>Asyncio Task Stack Traces</h3>

              <input
                style={{ ...styles.input, width: '90%' }}
                type="text"
                value={asyncSearch}
                onChange={event => setAsyncSearch(event.target.value)}
                placeholder="Search async tasks..."
              />

              <p style={styles.muted}>
                {asyncTasks.split('\n').length} total lines
              </p>

              <pre style={styles.output}>
                {filteredAsyncTasks || 'No matching lines found.'}
              </pre>
            </div>
          )}
        </section>

        {/* Footer */}
        <footer style={{
          textAlign: 'center',
          color: '#64748b',
          padding: '20px'
        }}>
          TachyonPulse | Performance Monitoring Platform
        </footer>

      </div>
    </div>
  )
}

export default App
