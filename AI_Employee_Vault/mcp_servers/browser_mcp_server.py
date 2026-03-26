#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Browser MCP Server - Model Context Protocol server for browser automation.

This MCP server provides browser automation capabilities using Playwright:
- Navigate to URLs
- Take screenshots
- Click elements
- Type text
- Fill forms
- Execute JavaScript
- Wait for conditions

This is a Silver Tier component for the Personal AI Employee project.

Setup:
1. Install dependencies: pip install mcp playwright
2. Install browsers: playwright install
3. Run server: python browser_mcp_server.py

Usage with Claude Code:
    claude --mcp-server "python browser_mcp_server.py"
"""

import sys
import json
import time
import logging
import base64
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any

# MCP SDK
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent, ImageContent
except ImportError:
    print("Error: MCP SDK not installed. Run: pip install mcp")
    sys.exit(1)

# Playwright
try:
    from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext
    from playwright._impl._errors import TimeoutError as PlaywrightTimeout
except ImportError:
    print("Error: Playwright not installed. Run: pip install playwright && playwright install")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stderr
)
logger = logging.getLogger('browser-mcp-server')


class BrowserMCPServer:
    """
    MCP Server for browser automation using Playwright.

    Provides tools for web navigation, interaction, and screenshots.
    """

    def __init__(self, headless: bool = True, timeout: int = 30000):
        """
        Initialize the Browser MCP Server.

        Args:
            headless: Run browser in headless mode (default: True)
            timeout: Default timeout in milliseconds (default: 30000)
        """
        self.headless = headless
        self.timeout = timeout

        # Browser state
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

        # Initialize MCP server
        self.server = Server('browser-mcp')

        # Register tools
        self._register_tools()

        logger.info(f'Browser MCP Server initialized (headless={headless})')

    def _ensure_browser(self) -> Page:
        """
        Ensure browser is running and return the current page.

        Returns:
            Current Page object
        """
        if not self.browser:
            self._launch_browser()
        return self.page

    def _launch_browser(self) -> bool:
        """
        Launch the browser.

        Returns:
            True if successful
        """
        try:
            self.playwright = sync_playwright().start()

            self.browser = self.playwright.chromium.launch(
                headless=self.headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--no-sandbox',
                    '--disable-dev-shm-usage'
                ]
            )

            self.context = self.browser.new_context(
                viewport={'width': 1280, 'height': 800},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )

            self.page = self.context.new_page()
            self.page.set_default_timeout(self.timeout)

            logger.info('Browser launched successfully')
            return True

        except Exception as e:
            logger.error(f'Failed to launch browser: {e}')
            return False

    def _close_browser(self):
        """Close the browser and clean up resources."""
        try:
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
            logger.info('Browser closed')
        except Exception as e:
            logger.error(f'Error closing browser: {e}')

    def _register_tools(self):
        """Register MCP tools."""

        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            return [
                Tool(
                    name='browser_navigate',
                    description='Navigate to a URL',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'url': {
                                'type': 'string',
                                'description': 'URL to navigate to'
                            },
                            'wait_until': {
                                'type': 'string',
                                'description': 'Wait until condition (default: networkidle)',
                                'enum': ['load', 'domcontentloaded', 'networkidle', 'commit']
                            }
                        },
                        'required': ['url']
                    }
                ),
                Tool(
                    name='browser_snapshot',
                    description='Get accessibility snapshot of the current page (shows element refs)',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'include_text': {
                                'type': 'boolean',
                                'description': 'Include full page text (default: false)'
                            }
                        }
                    }
                ),
                Tool(
                    name='browser_click',
                    description='Click an element on the page',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'selector': {
                                'type': 'string',
                                'description': 'CSS selector for the element to click'
                            },
                            'timeout': {
                                'type': 'integer',
                                'description': 'Timeout in milliseconds (default: 30000)'
                            }
                        },
                        'required': ['selector']
                    }
                ),
                Tool(
                    name='browser_type',
                    description='Type text into an input field',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'selector': {
                                'type': 'string',
                                'description': 'CSS selector for the input field'
                            },
                            'text': {
                                'type': 'string',
                                'description': 'Text to type'
                            },
                            'clear': {
                                'type': 'boolean',
                                'description': 'Clear field before typing (default: true)'
                            },
                            'delay': {
                                'type': 'integer',
                                'description': 'Delay between keystrokes in ms (default: 50)'
                            }
                        },
                        'required': ['selector', 'text']
                    }
                ),
                Tool(
                    name='browser_fill_form',
                    description='Fill multiple form fields',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'fields': {
                                'type': 'array',
                                'items': {
                                    'type': 'object',
                                    'properties': {
                                        'selector': {'type': 'string'},
                                        'value': {'type': 'string'}
                                    },
                                    'required': ['selector', 'value']
                                },
                                'description': 'Array of {selector, value} pairs'
                            }
                        },
                        'required': ['fields']
                    }
                ),
                Tool(
                    name='browser_take_screenshot',
                    description='Take a screenshot of the current page',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'type': {
                                'type': 'string',
                                'description': 'Image type',
                                'enum': ['png', 'jpeg'],
                                'default': 'png'
                            },
                            'full_page': {
                                'type': 'boolean',
                                'description': 'Capture full page (default: false)'
                            },
                            'quality': {
                                'type': 'integer',
                                'description': 'JPEG quality (0-100, default: 80)'
                            },
                            'save_path': {
                                'type': 'string',
                                'description': 'Optional path to save screenshot'
                            }
                        }
                    }
                ),
                Tool(
                    name='browser_evaluate',
                    description='Execute JavaScript in the browser',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'script': {
                                'type': 'string',
                                'description': 'JavaScript code to execute'
                            }
                        },
                        'required': ['script']
                    }
                ),
                Tool(
                    name='browser_get_text',
                    description='Get text content of an element',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'selector': {
                                'type': 'string',
                                'description': 'CSS selector for the element'
                            }
                        },
                        'required': ['selector']
                    }
                ),
                Tool(
                    name='browser_wait_for',
                    description='Wait for a condition (selector, text, or time)',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'selector': {
                                'type': 'string',
                                'description': 'CSS selector to wait for'
                            },
                            'text': {
                                'type': 'string',
                                'description': 'Text to wait for'
                            },
                            'timeout': {
                                'type': 'integer',
                                'description': 'Timeout in milliseconds (default: 30000)'
                            }
                        }
                    }
                ),
                Tool(
                    name='browser_press_key',
                    description='Press a keyboard key',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'key': {
                                'type': 'string',
                                'description': 'Key to press (e.g., "Enter", "ArrowDown")'
                            }
                        },
                        'required': ['key']
                    }
                ),
                Tool(
                    name='browser_go_back',
                    description='Navigate back in browser history',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'wait_until': {
                                'type': 'string',
                                'description': 'Wait until condition',
                                'enum': ['load', 'domcontentloaded', 'networkidle', 'commit']
                            }
                        }
                    }
                ),
                Tool(
                    name='browser_go_forward',
                    description='Navigate forward in browser history',
                    inputSchema={
                        'type': 'object',
                        'properties': {
                            'wait_until': {
                                'type': 'string',
                                'description': 'Wait until condition',
                                'enum': ['load', 'domcontentloaded', 'networkidle', 'commit']
                            }
                        }
                    }
                ),
                Tool(
                    name='browser_close',
                    description='Close the browser',
                    inputSchema={
                        'type': 'object',
                        'properties': {}
                    }
                )
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls."""
            try:
                if name == 'browser_navigate':
                    result = await self._navigate(arguments)
                elif name == 'browser_snapshot':
                    result = await self._snapshot(arguments)
                elif name == 'browser_click':
                    result = await self._click(arguments)
                elif name == 'browser_type':
                    result = await self._type(arguments)
                elif name == 'browser_fill_form':
                    result = await self._fill_form(arguments)
                elif name == 'browser_take_screenshot':
                    result = await self._screenshot(arguments)
                elif name == 'browser_evaluate':
                    result = await self._evaluate(arguments)
                elif name == 'browser_get_text':
                    result = await self._get_text(arguments)
                elif name == 'browser_wait_for':
                    result = await self._wait_for(arguments)
                elif name == 'browser_press_key':
                    result = await self._press_key(arguments)
                elif name == 'browser_go_back':
                    result = await self._go_back(arguments)
                elif name == 'browser_go_forward':
                    result = await self._go_forward(arguments)
                elif name == 'browser_close':
                    result = await self._close()
                else:
                    return [TextContent(type='text', text=f'Unknown tool: {name}')]

                return [TextContent(type='text', text=json.dumps(result, indent=2))]

            except Exception as e:
                logger.error(f'Tool execution error: {e}')
                return [TextContent(type='text', text=f'Error: {str(e)}')]

    async def _navigate(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Navigate to a URL."""
        page = self._ensure_browser()
        url = args.get('url')
        wait_until = args.get('wait_until', 'networkidle')

        logger.info(f'Navigating to: {url}')

        page.goto(url, wait_until=wait_until)

        return {
            'success': True,
            'url': page.url,
            'title': page.title(),
            'timestamp': datetime.now().isoformat()
        }

    async def _snapshot(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Get accessibility snapshot."""
        page = self._ensure_browser()
        include_text = args.get('include_text', False)

        # Get accessibility snapshot
        snapshot = page.accessibility.snapshot()

        result = {
            'success': True,
            'url': page.url,
            'title': page.title(),
            'snapshot': snapshot
        }

        if include_text:
            result['page_text'] = page.content()

        return result

    async def _click(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Click an element."""
        page = self._ensure_browser()
        selector = args.get('selector')
        timeout = args.get('timeout', self.timeout)

        logger.info(f'Clicking: {selector}')

        page.wait_for_selector(selector, timeout=timeout)
        page.click(selector)

        return {
            'success': True,
            'clicked': selector,
            'url': page.url,
            'timestamp': datetime.now().isoformat()
        }

    async def _type(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Type text into an input field."""
        page = self._ensure_browser()
        selector = args.get('selector')
        text = args.get('text')
        clear = args.get('clear', True)
        delay = args.get('delay', 50)

        logger.info(f'Typing into: {selector}')

        if clear:
            page.click(selector, click_count=3)  # Triple click to select all
            page.press(selector, 'Backspace')

        page.type(selector, text, delay=delay)

        return {
            'success': True,
            'typed': text,
            'selector': selector,
            'timestamp': datetime.now().isoformat()
        }

    async def _fill_form(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Fill multiple form fields."""
        page = self._ensure_browser()
        fields = args.get('fields', [])

        logger.info(f'Filling {len(fields)} form fields')

        for field in fields:
            selector = field.get('selector')
            value = field.get('value')
            page.fill(selector, value)

        return {
            'success': True,
            'fields_filled': len(fields),
            'timestamp': datetime.now().isoformat()
        }

    async def _screenshot(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Take a screenshot."""
        page = self._ensure_browser()
        screenshot_type = args.get('type', 'png')
        full_page = args.get('full_page', False)
        quality = args.get('quality', 80)
        save_path = args.get('save_path')

        logger.info('Taking screenshot')

        screenshot = page.screenshot(
            type=screenshot_type,
            full_page=full_page,
            quality=quality
        )

        # Encode as base64
        screenshot_b64 = base64.b64encode(screenshot).decode()

        result = {
            'success': True,
            'type': screenshot_type,
            'full_page': full_page,
            'size_bytes': len(screenshot),
            'screenshot_base64': screenshot_b64[:1000] + '...[truncated]',  # Preview only
            'timestamp': datetime.now().isoformat()
        }

        # Save to file if path provided
        if save_path:
            save_path = Path(save_path)
            save_path.parent.mkdir(parents=True, exist_ok=True)
            with open(save_path, 'wb') as f:
                f.write(screenshot)
            result['saved_to'] = str(save_path)

        return result

    async def _evaluate(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Execute JavaScript."""
        page = self._ensure_browser()
        script = args.get('script')

        logger.info(f'Executing JavaScript: {script[:50]}...')

        result = page.evaluate(script)

        return {
            'success': True,
            'result': result,
            'timestamp': datetime.now().isoformat()
        }

    async def _get_text(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Get text content of an element."""
        page = self._ensure_browser()
        selector = args.get('selector')

        logger.info(f'Getting text from: {selector}')

        element = page.query_selector(selector)
        if not element:
            return {
                'success': False,
                'error': f'Element not found: {selector}'
            }

        text = element.inner_text()

        return {
            'success': True,
            'selector': selector,
            'text': text,
            'timestamp': datetime.now().isoformat()
        }

    async def _wait_for(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Wait for a condition."""
        page = self._ensure_browser()
        selector = args.get('selector')
        text = args.get('text')
        timeout = args.get('timeout', self.timeout)

        logger.info('Waiting for condition')

        if selector:
            page.wait_for_selector(selector, timeout=timeout)
            return {
                'success': True,
                'waited_for': f'selector: {selector}',
                'timestamp': datetime.now().isoformat()
            }
        elif text:
            page.wait_for_function(f'document.body.innerText.includes("{text}")', timeout=timeout)
            return {
                'success': True,
                'waited_for': f'text: {text}',
                'timestamp': datetime.now().isoformat()
            }
        else:
            return {
                'success': False,
                'error': 'Must provide selector or text'
            }

    async def _press_key(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Press a keyboard key."""
        page = self._ensure_browser()
        key = args.get('key')

        logger.info(f'Pressing key: {key}')

        page.keyboard.press(key)

        return {
            'success': True,
            'key': key,
            'timestamp': datetime.now().isoformat()
        }

    async def _go_back(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Navigate back."""
        page = self._ensure_browser()
        wait_until = args.get('wait_until', 'networkidle')

        logger.info('Navigating back')

        page.go_back(wait_until=wait_until)

        return {
            'success': True,
            'url': page.url,
            'title': page.title(),
            'timestamp': datetime.now().isoformat()
        }

    async def _go_forward(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Navigate forward."""
        page = self._ensure_browser()
        wait_until = args.get('wait_until', 'networkidle')

        logger.info('Navigating forward')

        page.go_forward(wait_until=wait_until)

        return {
            'success': True,
            'url': page.url,
            'title': page.title(),
            'timestamp': datetime.now().isoformat()
        }

    async def _close(self) -> Dict[str, Any]:
        """Close the browser."""
        self._close_browser()

        return {
            'success': True,
            'status': 'browser_closed',
            'timestamp': datetime.now().isoformat()
        }

    async def run(self):
        """Run the MCP server using stdio transport."""
        logger.info('Starting Browser MCP Server...')

        try:
            async with stdio_server() as (read_stream, write_stream):
                await self.server.run(
                    read_stream,
                    write_stream,
                    self.server.create_initialization_options()
                )
        finally:
            self._close_browser()


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='Browser MCP Server')
    parser.add_argument(
        '--headless',
        type=bool,
        default=True,
        help='Run browser in headless mode (default: true)'
    )
    parser.add_argument(
        '--timeout',
        type=int,
        default=30000,
        help='Default timeout in milliseconds (default: 30000)'
    )

    args = parser.parse_args()

    server = BrowserMCPServer(headless=args.headless, timeout=args.timeout)

    try:
        import asyncio
        asyncio.run(server.run())
    except KeyboardInterrupt:
        logger.info('Browser MCP Server stopped')


if __name__ == '__main__':
    main()
