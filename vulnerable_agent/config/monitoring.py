from phoenix.otel import register

# Configure the Phoenix tracer
tracer_provider = register(
  project_name="vulnerable_agent", # Default is 'default'
  auto_instrument=True # Auto-instrument your app based on installed OI dependencies
)