# 🔧 Fix OpenAI tool_choice Error

## Issue

The backend is failing to start due to OpenAI configuration error:
```
openai.BadRequestError: Error code: 400 - {'error': "Invalid tool_choice type: 'object'. Supported string values: none, auto, required"}
```

This error occurs in `graph_mcp.py` line 14 when trying to use OpenAI with an invalid `tool_choice` parameter.

---

## Solution

The `tool_choice` parameter in OpenAI API calls must be one of these string values:
- `"none"`
- `"auto"`
- `"required"`

Currently, the code is passing an object instead of a string.

---

## How to Fix

### Option 1: Modify graph_mcp.py

Find where `tool_choice` is being set and ensure it's a string:

```python
# Before (causing error)
tool_choice = {"type": "auto"}  # This is an object

# After (fixed)
tool_choice = "auto"  # This is a string
```

### Option 2: Add validation

Add validation before making OpenAI calls:

```python
# Validate tool_choice
if isinstance(tool_choice, dict):
    tool_choice = tool_choice.get("type", "auto")

if tool_choice not in ["none", "auto", "required"]:
    tool_choice = "auto"  # Default value
```

### Option 3: Disable tools temporarily

If you don't need tools, disable them:

```python
# In OpenAI API call
response = await openai_client.chat.completions.create(
    model="gpt-4",
    messages=messages,
    tool_choice="none",  # Disable tools
    tools=None
)
```

---

## Implementation

Since we can't easily modify the running container, here are the steps to fix:

1. **Stop the backend container**:
   ```powershell
   docker stop archer_backend
   ```

2. **Modify the `graph_mcp.py` file** to fix the tool_choice issue

3. **Rebuild the backend image**:
   ```powershell
   docker-compose build archer-backend
   ```

4. **Start the backend**:
   ```powershell
   docker-compose up -d archer-backend
   ```

5. **Test the fix**:
   ```powershell
   curl http://localhost:8000/health
   ```

---

## Alternative Quick Fix

If you can't rebuild the image, you can:

1. **Remove the tools configuration** from the OpenAI calls
2. **Use a simpler model** that doesn't require tools
3. **Temporarily disable the agent routes** that are causing the error

---

## Next Steps

Once the OpenAI configuration is fixed:
1. The backend will start successfully
2. Our LLM route (`/llm/generate`) will be available
3. The GUI will be able to connect to the backend

---

**Need help?** Let me know if you'd like me to:
- Provide the exact code changes needed
- Help you modify the graph_mcp.py file
- Suggest alternative approaches

The backend needs to be fixed before we can test our LLM route.
