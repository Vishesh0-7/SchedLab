# OS Scheduling and Banker's Algorithm Simulator

A full-stack web application for simulating CPU scheduling algorithms and the Banker's algorithm for deadlock avoidance. Built with **React + Vite** frontend and **FastAPI** backend.

## 🚀 Features

### CPU Scheduling Algorithms
- **FCFS** (First Come First Serve) - Non-preemptive
- **SJF** (Shortest Job First) - Non-preemptive  
- **SRTF** (Shortest Remaining Time First) - Preemptive
- **Priority Scheduling** - Both preemptive and non-preemptive
- **Round Robin** - Time quantum-based preemptive scheduling
- **I/O Burst Support** - Handle processes with I/O operations

### Banker's Algorithm
- Deadlock avoidance using resource allocation analysis
- Safe state detection with step-by-step explanation
- Safe sequence generation when system is safe
- Resource request validation and simulation

### Frontend Features
- 📱 **Responsive Design** - Works on desktop, tablet, and mobile
- 🎨 **Modern UI** - Clean interface built with Tailwind CSS
- 📊 **Interactive Tables** - Editable process and resource tables
- 📈 **Visual Results** - Gantt charts, metrics tables, and status indicators
- ⚡ **Real-time Validation** - Form validation with helpful error messages
- 🔄 **API Integration** - Seamless communication with backend

### Backend Features
- 🛡️ **Input Validation** - Comprehensive data validation with Pydantic
- 📐 **Algorithm Implementations** - Efficient, well-documented algorithms
- 🔍 **Error Handling** - Detailed error messages for debugging
- 📚 **API Documentation** - Auto-generated interactive documentation
- 🧪 **Test Suite** - Comprehensive testing with sample data

## 📁 Project Structure

```
OS_Schedular/
├── backend/                    # FastAPI Backend
│   ├── main.py                # FastAPI application entry point
│   ├── models.py              # Pydantic data models
│   ├── cpu_scheduling.py      # CPU scheduling algorithms
│   ├── bankers.py            # Banker's algorithm implementation
│   ├── utils.py              # Utility functions
│   ├── test_api.py           # API testing suite
│   ├── demo.py               # Backend demonstration
│   ├── requirements.txt      # Python dependencies
│   ├── start_server.bat      # Windows startup script
│   └── start_server.sh       # Linux/Mac startup script
│
├── frontend/                   # React Frontend
│   ├── src/
│   │   ├── components/       # React components
│   │   │   ├── CPUSchedulingForm.jsx
│   │   │   ├── BankersAlgorithmForm.jsx
│   │   │   └── ResultsDisplay.jsx
│   │   ├── services/         # API services
│   │   │   └── apiService.js
│   │   ├── App.jsx           # Main App component
│   │   ├── App.css           # Custom styles
│   │   ├── index.css         # Global styles with Tailwind
│   │   └── main.jsx          # React entry point
│   ├── public/               # Static assets
│   ├── package.json          # Node.js dependencies
│   ├── tailwind.config.js    # Tailwind CSS configuration
│   ├── postcss.config.js     # PostCSS configuration
│   ├── vite.config.js        # Vite configuration
│   ├── start_frontend.bat    # Windows startup script
│   └── start_frontend.sh     # Linux/Mac startup script
│
└── README.md                   # This file
```

## 🛠️ Installation & Setup

### Prerequisites
- **Python 3.7+** for backend
- **Node.js 16+** for frontend
- **Git** (optional, for cloning)

### Option 1: Quick Start (Recommended)

**1. Start Backend:**
```bash
# Windows
cd backend
start_server.bat

# Linux/Mac
cd backend
chmod +x start_server.sh
./start_server.sh
```

**2. Start Frontend (in a new terminal):**
```bash
# Windows
cd frontend
start_frontend.bat

# Linux/Mac
cd frontend
chmod +x start_frontend.sh
./start_frontend.sh
```

### Option 2: Manual Setup

**Backend Setup:**
```bash
cd backend
pip install -r requirements.txt
python main.py
```

**Frontend Setup:**
```bash
cd frontend
npm install
npm run dev
```

### 🌐 Access the Application

- **Frontend (React)**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Alternative API Docs**: http://localhost:8000/redoc

## 💻 Usage Guide

### CPU Scheduling

1. **Select Algorithm**: Choose from FCFS, SJF, SRTF, Priority, or Round Robin
2. **Configure Processes**: 
   - Add/remove processes using the table
   - Set PID, arrival time, burst time
   - Set priority (for priority algorithms)
   - Set time quantum (for Round Robin)
3. **Run Simulation**: Click "Run CPU Scheduling"
4. **View Results**:
   - Average metrics (waiting time, turnaround time, response time)
   - CPU utilization percentage
   - Gantt chart visualization
   - Detailed process metrics table

### Banker's Algorithm

1. **Configure System**:
   - Set number of processes and resources
   - Use "Load Safe Example" or "Load Unsafe Example" for quick testing
2. **Input Matrices**:
   - **Allocation Matrix**: Current resource allocation
   - **Max Matrix**: Maximum resource demand
   - **Available Resources**: Currently available resources
3. **Run Algorithm**: Click "Run Banker's Algorithm"
4. **View Results**:
   - Safety status (Safe/Unsafe)
   - Safe sequence (if system is safe)
   - Need matrix calculation
   - Step-by-step allocation process

## 🧪 Testing

### Backend Testing
```bash
cd backend
python test_api.py
```

### Manual API Testing
```bash
# Test CPU Scheduling
curl -X POST "http://localhost:8000/cpu-scheduling" \
     -H "Content-Type: application/json" \
     -d '{"processes":[{"pid":0,"arrival_time":0,"burst_time":8}],"algorithm":"FCFS"}'

# Test Banker's Algorithm
curl -X POST "http://localhost:8000/bankers" \
     -H "Content-Type: application/json" \
     -d '{"num_processes":3,"num_resources":3,"allocation_matrix":[[0,1,0],[2,0,0],[3,0,2]],"max_matrix":[[7,5,3],[3,2,2],[9,0,2]],"available_resources":[3,3,2]}'
```

## 📊 Example Scenarios

### CPU Scheduling Example
```json
{
  "processes": [
    {"pid": 0, "arrival_time": 0, "burst_time": 8, "priority": 3},
    {"pid": 1, "arrival_time": 1, "burst_time": 4, "priority": 1},
    {"pid": 2, "arrival_time": 2, "burst_time": 9, "priority": 4},
    {"pid": 3, "arrival_time": 3, "burst_time": 5, "priority": 2}
  ],
  "algorithm": "Priority"
}
```

### Banker's Algorithm Example (Safe State)
```json
{
  "num_processes": 5,
  "num_resources": 3,
  "allocation_matrix": [
    [0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]
  ],
  "max_matrix": [
    [7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]
  ],
  "available_resources": [3, 3, 2]
}
```

## 🎨 UI Features

### Responsive Design
- ✅ Mobile-friendly layout
- ✅ Tablet and desktop optimized
- ✅ Touch-friendly controls

### Interactive Elements
- ✅ Editable tables for process input
- ✅ Dynamic form validation
- ✅ Real-time error feedback
- ✅ Loading states and animations
- ✅ Tabbed interface for algorithm selection

### Visual Results
- ✅ Color-coded Gantt charts
- ✅ Metric cards with color coding
- ✅ Status indicators (safe/unsafe)
- ✅ Step-by-step process visualization

## 🔧 Customization

### Adding New Algorithms
1. **Backend**: Add algorithm implementation in `cpu_scheduling.py`
2. **Frontend**: Add algorithm option in `CPUSchedulingForm.jsx`
3. **Models**: Update validation in `models.py` if needed

### Styling Changes
- Modify `tailwind.config.js` for theme changes
- Update component styles in individual `.jsx` files
- Add custom CSS in `App.css` for specific styling

### API Endpoints
- Backend endpoints are defined in `main.py`
- Frontend API calls are in `apiService.js`
- Add new endpoints following the existing pattern

## 🐛 Troubleshooting

### Common Issues

**Backend won't start:**
- ✅ Check Python version: `python --version`
- ✅ Install dependencies: `pip install -r requirements.txt`
- ✅ Check port 8000 availability

**Frontend won't start:**
- ✅ Check Node.js version: `node --version`
- ✅ Install dependencies: `npm install`
- ✅ Check port 5173 availability

**API connection issues:**
- ✅ Ensure backend is running on http://localhost:8000
- ✅ Check CORS settings in `main.py`
- ✅ Verify API endpoints in browser

**Styling issues:**
- ✅ Ensure Tailwind CSS is properly configured
- ✅ Check `tailwind.config.js` content paths
- ✅ Verify PostCSS configuration

### Error Messages
- **"Cannot connect to server"**: Backend is not running
- **"Validation error"**: Check input data format
- **"Time quantum required"**: Set time quantum for Round Robin
- **"Priority missing"**: Set priority for priority algorithms

## 📈 Performance

### Backend Performance
- ⚡ Efficient algorithm implementations
- ⚡ Input validation with Pydantic
- ⚡ Minimal memory usage
- ⚡ Fast JSON serialization

### Frontend Performance
- ⚡ React functional components with hooks
- ⚡ Vite for fast development and building
- ⚡ Tailwind CSS for optimized styling
- ⚡ Lazy loading for better user experience

## 🔒 Security

### Input Validation
- ✅ Server-side validation with Pydantic
- ✅ Client-side validation for better UX
- ✅ SQL injection prevention (no database used)
- ✅ XSS prevention with React's built-in protection

### CORS Configuration
- ✅ Configurable CORS settings
- ✅ Restricted origins for production use
- ✅ Secure headers implementation

## 📚 Educational Use

This simulator is perfect for:
- 🎓 **Operating Systems Courses**
- 📖 **Algorithm Visualization**
- 🔬 **Research and Analysis**
- 👩‍💻 **Programming Practice**
- 📊 **Performance Comparison**

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📄 License

This project is for educational purposes. Feel free to use and modify for learning and teaching.

## 🆘 Support

For questions or issues:
1. Check the troubleshooting section above
2. Review the API documentation at `/docs`
3. Run the test suite to verify functionality
4. Check browser console for error messages

---

**Built with ❤️ for learning Operating Systems concepts**