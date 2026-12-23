# AI Usage Log

This document records the AI assistance, developer contributions, implementation challenges and verification activities throughout the development of Twiggy Genie.

## Day 1 – 21 December 2026

### AI Tool Used

ChatGPT

### Purpose of AI Assistance

- Understanding challenge requirements
- Project architecture planning
- Technology stack selection
- Development roadmap preparation
- Database schema design
- Backend code generation
- Dataset seeding implementation
- Authentication implementation
- JWT token implementation
- Evaluation token endpoint implementation
- Documentation preparation

### Developer Contributions

- Local development environment setup
- Project folder creation
- Dependency installation
- Code integration
- Database initialization
- Dataset import and verification
- API testing
- Git repository management
- GitHub repository creation

### Verification

- Database initialization successful
- 120 restaurants imported successfully
- 3,000 dishes imported successfully
- Six supported cities verified
- Authentication and evaluation endpoint testing completed locally, as reported by the developer

## Day 2 – 22 December 2026

### AI Tool Used

ChatGPT

### Purpose of AI Assistance

- Commerce backend architecture
- User profile management implementation
- Dietary preference validation
- Allergen normalization
- Food safety guardrail implementation
- Restaurant search and filtering
- Menu compatibility filtering
- Haversine distance calculation
- Delivery ETA estimation
- Cart database model design
- Cart management implementation
- Budget enforcement
- Order confirmation model design
- Confirmation token generation
- Cart fingerprint generation
- Order placement implementation
- Duplicate order prevention
- High-value order confirmation checks
- Delivery status simulation
- Order tracking implementation
- Order cancellation implementation
- Runtime error investigation
- API testing guidance
- Documentation updates

### Developer Contributions

- Created and integrated backend models, schemas, services and API routes
- Updated database tables
- Executed local development commands
- Tested authentication and profile management
- Tested restaurant discovery and cart operations
- Tested order preview and placement
- Performed order tracking and cancellation testing
- Investigated runtime errors using terminal tracebacks
- Corrected file placement and integrated updated code
- Verified REST API registration
- Verified Python compilation
- Verified dependency integrity
- Verified Git exclusion rules

### Implementation Challenges

- Incorrect function indentation
- Circular imports between models and services
- Incorrect Python module imports
- API endpoint code placed inside database model files
- Duplicate SQLAlchemy model registration
- Timezone-aware and timezone-naive datetime comparisons
- FastAPI router introspection compatibility
- Trailing whitespace in source files

### Resolutions

- Separated database models, services and API responsibilities
- Corrected module-level function indentation
- Removed circular and incorrect imports
- Restored the Orders API router
- Used atomic confirmation updates with session synchronization disabled
- Used the OpenAPI schema to verify registered endpoints
- Identified trailing whitespace for cleanup before committing

### Verification Results

- 17 REST API endpoints successfully registered
- Backend modules successfully compiled
- No broken Python package requirements found
- Environment file excluded from Git
- Virtual environment excluded from Git
- Local SQLite database excluded from Git
- Manual order placement successfully demonstrated
- Order tracking and cancellation testing reported as completed by the developer

### Known Limitations

- Comprehensive automated integration tests are pending
- Complete user isolation test results have not yet been recorded
- Concurrent order tracking and cancellation protection requires further hardening
- MCP integration has not yet been implemented
- AI agent confirmation enforcement and prompt injection protection are pending
- Production deployment and end-to-end evaluations are pending

## Responsible AI Usage

AI assistance is used for development guidance, architecture planning, code generation, debugging, testing guidance and documentation.

The developer is responsible for reviewing, integrating, testing and understanding the implementation.

AI-generated code is not assumed to be correct without verification. Test results, implementation limitations and pending features are documented transparently.

This log will be updated throughout the development process.

## Day 3 - MCP Server Development

Date: 23 December 2026

### AI Assistance

- MCP SDK 2.4.0 compatibility analysis.
- JWT token verifier implementation.
- Authenticated user context management.
- Implementation of eight mandatory commerce tools.
- Streamable HTTP transport integration.
- FastAPI lifecycle integration.
- MCP client integration testing.
- Debugging SDK stream unpacking differences.
- Order lifecycle and user isolation test development.

### Developer Contributions

- Implemented and integrated generated code locally.
- Inspected installed SDK interfaces.
- Executed compilation and authentication checks.
- Verified MCP tool registration.
- Tested HTTP endpoints and authenticated communication.
- Executed the complete MCP integration test script.

### Pending Work

- Genie conversational AI agent.
- Application-controlled user confirmation.
- Multi-turn cart modifications.
- Frontend interface.
- Evaluation benchmark.
- Production deployment.
