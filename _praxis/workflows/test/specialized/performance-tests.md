# Workflow: Performance Tests

**Phase**: Test (Phase 8)
**Agent**: Test Engineer
**Command**: `/test:performance`

## Purpose
Plan and describe performance test scenarios — load, stress, and spike tests — with baseline metrics, targets, and test configurations.

## Input
- `_praxis-output/architecture/architecture.md` (NFR targets)
- `_praxis-output/planning/PRD.md` (performance requirements)

## Output
- `_praxis-output/reviews/performance-test-plan.md`

## Steps

### 1. Extract Performance Requirements
From PRD NFRs, identify:
- Response time targets (e.g., < 200ms at p95)
- Throughput targets (e.g., 1000 requests/second)
- Concurrent user targets (e.g., 500 simultaneous)
- Error rate targets (e.g., < 0.1%)

### 2. Identify Critical Endpoints
- Endpoints with high traffic volume
- Endpoints with complex processing
- Endpoints with database-intensive operations
- Authentication endpoints

### 3. Define Test Scenarios

**Load Test**:
- Gradual ramp-up to expected load
- Sustain for defined duration
- Verify response times and error rates

**Stress Test**:
- Increase load beyond expected capacity
- Identify breaking point
- Verify graceful degradation

**Spike Test**:
- Sudden burst of traffic
- Verify system handles and recovers
- Measure recovery time

**Soak Test** (optional):
- Sustained load over extended period
- Detect memory leaks, connection pool exhaustion
- Verify stability over time

### 4. Define Baseline Metrics
Before testing, establish:
- Average response time per endpoint
- p50, p95, p99 response times
- Throughput (requests/second)
- Error rate under normal load

### 5. Test Configuration
- Recommended tool (e.g., k6, Locust, Artillery, JMeter)
- Test data requirements
- Environment requirements
- Monitoring dashboards to observe during tests

### 6. Output
Write performance test plan to `_praxis-output/reviews/performance-test-plan.md`
