#!/bin/bash

# Smart JSON Fixer - Run Script
# Automatically handles dependencies and runs the application

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python is installed
check_python() {
    if command -v python3 &> /dev/null; then
        PYTHON_CMD="python3"
        print_success "Python3 found: $(python3 --version)"
    elif command -v python &> /dev/null; then
        PYTHON_CMD="python"
        print_success "Python found: $(python --version)"
    else
        print_error "Python is not installed. Please install Python 3.6+ and try again."
        exit 1
    fi
}

# Check Python version
check_python_version() {
    local version=$($PYTHON_CMD -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
    local major=$(echo $version | cut -d. -f1)
    local minor=$(echo $version | cut -d. -f2)
    
    if [ "$major" -lt 3 ] || ([ "$major" -eq 3 ] && [ "$minor" -lt 6 ]); then
        print_error "Python 3.6+ is required. Found: $version"
        exit 1
    fi
    
    print_success "Python version check passed: $version"
}

# Check if pip is available
check_pip() {
    if command -v pip3 &> /dev/null; then
        PIP_CMD="pip3"
    elif command -v pip &> /dev/null; then
        PIP_CMD="pip"
    else
        print_warning "pip not found. Installing pip..."
        if command -v apt-get &> /dev/null; then
            sudo apt-get update && sudo apt-get install -y python3-pip
            PIP_CMD="pip3"
        elif command -v yum &> /dev/null; then
            sudo yum install -y python3-pip
            PIP_CMD="pip3"
        elif command -v brew &> /dev/null; then
            brew install python
            PIP_CMD="pip3"
        else
            print_error "Could not install pip automatically. Please install pip manually."
            exit 1
        fi
    fi
    
    print_success "pip found: $($PIP_CMD --version)"
}

# Install dependencies if needed
install_dependencies() {
    if [ -f "requirements.txt" ]; then
        print_status "Checking dependencies..."
        
        # Check if requirements.txt has actual dependencies
        if grep -q "^[^#]" requirements.txt; then
            print_status "Installing dependencies from requirements.txt..."
            $PIP_CMD install -r requirements.txt --user
            print_success "Dependencies installed successfully"
        else
            print_status "No external dependencies required (using standard library only)"
        fi
    else
        print_warning "requirements.txt not found, skipping dependency installation"
    fi
}

# Make all Python scripts executable
make_executable() {
    local scripts=("json_fixer.py" "advanced_json_fixer.py" "robust_json_fixer.py" "specialized_fixer.py")
    
    for script in "${scripts[@]}"; do
        if [ -f "$script" ]; then
            chmod +x "$script"
            print_success "Made $script executable"
        else
            print_warning "$script not found, skipping"
        fi
    done
}

# Try JSON fixers in sequence until one succeeds
try_json_fixers() {
    local fixers=("json_fixer.py" "advanced_json_fixer.py" "robust_json_fixer.py" "specialized_fixer.py")
    local fixer_names=("Main JSON Fixer" "Advanced JSON Fixer" "Robust JSON Fixer" "Specialized Fixer")
    
    for i in "${!fixers[@]}"; do
        local fixer="${fixers[$i]}"
        local name="${fixer_names[$i]}"
        
        if [ -f "$fixer" ]; then
            print_status "Trying $name..."
            
            # Run the fixer and capture the exit code
            local temp_output=$(mktemp)
            if echo -e "$1\ny\n$2" | $PYTHON_CMD "$fixer" > "$temp_output" 2>&1; then
                # Check if the output contains success indicators
                if grep -q "✅.*successfully" "$temp_output" || grep -q "✅.*fixed" "$temp_output" || grep -q "✅.*JSON is already valid" "$temp_output" || grep -q "💾.*saved" "$temp_output"; then
                    print_success "$name succeeded!"
                    echo ""
                    print_status "Running $name interactively..."
                    echo -e "$1\ny\n$2" | $PYTHON_CMD "$fixer"
                    rm -f "$temp_output"
                    return 0
                else
                    print_warning "$name failed, trying next fixer..."
                fi
            else
                print_warning "$name failed, trying next fixer..."
            fi
            rm -f "$temp_output"
        else
            print_warning "$fixer not found, skipping..."
        fi
    done
    
    print_error "All JSON fixers failed!"
    return 1
}

# Interactive mode - ask user for file path
interactive_mode() {
    echo ""
    print_success "All checks passed! Starting JSON Fixer..."
    echo ""
    
    # Get file path from user
    read -p "Enter JSON file path: " file_path
    if [ -z "$file_path" ]; then
        print_error "No file path provided"
        return 1
    fi
    
    # Check if file exists
    if [ ! -f "$file_path" ]; then
        print_error "File '$file_path' not found"
        return 1
    fi
    
    # Generate output path
    base_name=$(basename "$file_path" | sed 's/\.[^.]*$//')
    ext=$(echo "$file_path" | sed 's/.*\.//')
    output_path="${base_name}_fixed.${ext}"
    
    print_status "Will save fixed JSON to: $output_path"
    echo ""
    
    # Try fixers in sequence
    try_json_fixers "$file_path" "$output_path"
}

# Main execution
main() {
    echo "🔧 Smart JSON Fixer - Starting..."
    echo "=================================="
    
    # Check system requirements
    check_python
    check_python_version
    check_pip
    
    # Install dependencies
    install_dependencies
    
    # Make scripts executable
    make_executable
    
    # Check if file path was provided as argument
    if [ $# -eq 1 ]; then
        file_path="$1"
        if [ ! -f "$file_path" ]; then
            print_error "File '$file_path' not found"
            exit 1
        fi
        
        # Generate output path
        base_name=$(basename "$file_path" | sed 's/\.[^.]*$//')
        ext=$(echo "$file_path" | sed 's/.*\.//')
        output_path="${base_name}_fixed.${ext}"
        
        print_status "Processing file: $file_path"
        print_status "Will save fixed JSON to: $output_path"
        echo ""
        
        # Try fixers in sequence
        try_json_fixers "$file_path" "$output_path"
    else
        # Interactive mode
        interactive_mode
    fi
}

# Run main function
main "$@"
