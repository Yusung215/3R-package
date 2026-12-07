# Final Project Reflection

## Shao Chien Chang (s1234560108-netizen)

### What You Learned

Before taking this course, my experience was mainly focused on statistical modeling, machine learning, and data analysis. I usually paid more attention to whether an analysis produced reasonable results than to how the code was organized, tested, and shared with others. Through this course, I learned how to develop a more reliable and maintainable data analysis workflow using Python packages, virtual environments, Git, pull requests, automated testing, CI, Docker, FastAPI, and Docker Compose.

In our final NBA Analytics project, my main contribution was strengthening the backend API integration tests. I added five test cases covering unknown query parameters, invalid parameter types, invalid minimum games values, unsupported ranking metrics, and duplicate player selection. These tests verified that invalid requests were properly rejected with HTTP 422 responses. After adding the tests, all 99 tests passed, with a unit test coverage of 81% and a Pylint score of 10/10. I also practiced the collaborative Git workflow by creating my own feature branch, submitting a pull request, and having my teammate review and merge it.

The most challenging problem I encountered was running our application on my Apple Silicon Mac. The released backend Docker image did not support ARM64, so I initially ran both containers using AMD64 emulation. However, the frontend encountered a QEMU segmentation fault. I eventually resolved the problem using a local Docker Compose override, allowing the backend to run under AMD64 emulation while the frontend ran natively on ARM64. Both services then worked successfully, and all six Season Overview statistics matched the expected results.

I also developed a clearer understanding of the three Rs. Repeatability means obtaining consistent results under the same conditions, such as running the same NBA analysis twice locally. Replicability means obtaining consistent results under slightly different conditions, such as comparing local execution with Docker execution. My successful Mac verification provided additional evidence of cross-environment consistency. Reproducibility involves obtaining consistent findings under substantially different conditions, such as independently implementing the same statistical analysis. Although we did not perform an independent implementation, I now understand the importance of distinguishing these three concepts.

### Your Plan for Applying It

I plan to apply what I learned in this course to my master's thesis, which focuses on causal inference and machine learning. Research in this area often involves multiple simulation settings, statistical models, and performance comparisons. Maintaining a reliable analysis workflow is especially important when experiments need to be repeated or verified by other researchers.

I plan to take the following three steps:

1. **Organize and manage my research code.** Within the next week, I will separate reusable simulation, estimation, and evaluation functions from individual experiment scripts. I will use Git for version control, document the dependencies, and maintain an isolated execution environment. This step will be successful when a selected experiment can be executed by following the documented instructions without manually reconstructing its environment.

2. **Introduce automated testing.** Within the next two weeks, I will develop tests for data generation, statistical calculations, and model evaluation. I will also test invalid inputs and use appropriate numerical tolerances when comparing derived results. The goal is to detect implementation errors before running large simulation experiments and to ensure that existing functionality remains correct after code changes.

3. **Establish a repeatable and shareable research workflow.** Within the next month, I will document experiment configurations, random seeds, package versions, and execution commands. I will select a representative experiment and compare its results across repeated local runs and an isolated execution environment, using Docker where appropriate. This step will be successful when the results agree under predefined comparison criteria and another researcher can follow the documented workflow.

Overall, this course helped me realize that a successful data analysis is not only about obtaining meaningful statistical results. It is also about making the entire process transparent, testable, maintainable, and verifiable by others.