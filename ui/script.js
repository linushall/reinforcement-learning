class TestComparisonApp {
  constructor() {
    this.comparisons = [];
    this.comparisonCount = 0;
    this.init();
  }

  getSimilarityColor(similarity) {
    // Clamp similarity between 0 and 1
    const clampedSimilarity = Math.max(0, Math.min(1, similarity));
    
    // Calculate RGB values for gradient from red to darker green
    const red = Math.round(255 * (1 - clampedSimilarity));
    const green = Math.round(180 * clampedSimilarity); // Darker green (180 instead of 255)
    const blue = 0;
    
    return `rgb(${red}, ${green}, ${blue})`;
  }

  async init() {
    await this.loadDataFromAPI();
  }

  async loadDataFromAPI() {
    try {
      const response = await fetch('http://127.0.0.1:8000/prompts');

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      if (!Array.isArray(data) || data.length === 0) {
        throw new Error('No data received from API');
      }

      data.forEach((item, index) => {
        this.comparisonCount++;
        const comparison = {
          id: this.comparisonCount,
          ideal_input: item.ideal_input || '',
          prompt_output: item.prompt_output || '',
          prompt: item.prompt || `Test Comparison ${this.comparisonCount}`,
          prompt_cosine_similarity: item.prompt_cosine_similarity || 0
        };

        this.comparisons.push(comparison);
        this.renderComparison(comparison);
      });
    } catch (error) {
      console.error('Failed to load data from API:', error);
      this.showError(`Failed to load test data: ${error.message}`);
    }
  }

  showError(message) {
    const container = document.getElementById('comparisons');
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-message';
    errorDiv.innerHTML = `
      <div class="error-content">
        <h3>Error Loading Data</h3>
        <p>${message}</p>
        <p>Please check that the API server is running on http://0.0.0.0:8000/prompts</p>
      </div>
    `;
    container.appendChild(errorDiv);
  }

  addComparison() {
    this.comparisonCount++;
    const comparison = {
      id: this.comparisonCount,
      ideal_input: '',
      prompt_output: '',
      prompt: `Test Comparison ${this.comparisonCount}`,
      prompt_cosine_similarity: 0
    };

    this.comparisons.push(comparison);
    this.renderComparison(comparison);
  }

  renderComparison(comparison) {
    const container = document.getElementById('comparisons');
    const comparisonDiv = document.createElement('div');
    comparisonDiv.className = 'comparison-window';
    comparisonDiv.id = `comparison-${comparison.id}`;

    comparisonDiv.innerHTML = `
      <div class="comparison-header">
        <div class="header-top">
          <div class="prompt-title">Prompt</div>
          <div class="similarity-score" style="background-color: ${this.getSimilarityColor(comparison.prompt_cosine_similarity)}">Similarity: ${comparison.prompt_cosine_similarity.toFixed(3)}</div>
        </div>
        <textarea class="comparison-prompt" readonly>${comparison.prompt}</textarea>
      </div>

      <div class="comparison-content">
        <div class="test-panel expected-panel">
          <div class="panel-header">Expected Result</div>
          <textarea class="test-input" readonly>${comparison.ideal_input}</textarea>
        </div>

        <div class="test-panel actual-panel">
          <div class="panel-header">Actual Result</div>
          <textarea class="test-input" readonly>${comparison.prompt_output}</textarea>
        </div>
      </div>
    `;

    container.appendChild(comparisonDiv);
    
    // Auto-resize all textareas to fit content
    const promptTextarea = comparisonDiv.querySelector('.comparison-prompt');
    this.autoResizeTextarea(promptTextarea);
    
    const resultTextareas = comparisonDiv.querySelectorAll('.test-input');
    this.synchronizePanelHeights(resultTextareas);
  }

  synchronizePanelHeights(textareas) {
    // First, auto-resize all textareas to their content
    textareas.forEach(textarea => this.autoResizeTextarea(textarea));
    
    // Find the maximum height needed
    let maxHeight = 0;
    textareas.forEach(textarea => {
      const height = textarea.scrollHeight;
      if (height > maxHeight) {
        maxHeight = height;
      }
    });
    
    // Set all textareas to the same height
    textareas.forEach(textarea => {
      textarea.style.height = maxHeight + 'px';
    });
  }

  autoResizeTextarea(textarea) {
    textarea.style.height = 'auto';
    textarea.style.height = textarea.scrollHeight + 'px';
  }

  updatePrompt(id, prompt) {
    const comparison = this.comparisons.find(c => c.id === id);
    if (comparison) {
      comparison.prompt = prompt;
    }
  }

  updateIdealInput(id, text) {
    const comparison = this.comparisons.find(c => c.id === id);
    if (comparison) {
      comparison.ideal_input = text;
    }
  }

  updatePromptOutput(id, text) {
    const comparison = this.comparisons.find(c => c.id === id);
    if (comparison) {
      comparison.prompt_output = text;
    }
  }

  removeComparison(id) {
    this.comparisons = this.comparisons.filter(c => c.id !== id);
    const element = document.getElementById(`comparison-${id}`);
    if (element) {
      element.remove();
    }
  }

  clearComparison(id) {
    const comparison = this.comparisons.find(c => c.id === id);
    if (comparison) {
      comparison.ideal_input = '';
      comparison.prompt_output = '';

      const comparisonElement = document.getElementById(`comparison-${id}`);
      const textareas = comparisonElement.querySelectorAll('.test-input');
      textareas.forEach(textarea => textarea.value = '');
    }
  }
}

// Initialize the app
const app = new TestComparisonApp();